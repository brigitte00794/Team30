"""Appels au modèle Meta Muse Spark (API compatible OpenAI).

Le modèle COMPREND le texte du technicien et rend un JSON validé par Pydantic. Il ne rend jamais de prix,
de montant, d'issue ni de date : c'est le code qui calcule (specs 04 à 09).
Si le modèle est indisponible (pas de clé, panne, 429, budget du jour atteint), appeler() rend None
et l'appelant utilise l'analyseur par règles (spec 02, tâche 1.3).
"""
import hashlib
import logging
import threading
import time
from datetime import date
from decimal import Decimal

import openai
from pydantic import BaseModel, ValidationError

from .config import reglages

journal = logging.getLogger("dicte.llm")

PAUSE_APRES_PANNE_S = 60          # après une panne ou un 429, on laisse l'API tranquille une minute
# Meta rend parfois un 404 « modèle introuvable » passager : on réessaie 4 fois (3,25 s d'attente au plus)
# avant de conclure à une panne, comme le font d'autres équipes du hackathon.
ATTENTES_APRES_404_S = (0.15, 0.4, 0.9, 1.8)
# Un 404 qui résiste à ces essais ne se règle pas en une minute (accès refusé par Meta) : pause de 30 min,
# pour que les bons restent rapides et que /api/health affiche « regles ».
PAUSE_APRES_404_S = 30 * 60
CONSIGNE_JSON = "\nRéponds uniquement avec l'objet JSON, sans aucun texte autour."

# Consommation du jour (en mémoire). Le budget suit la vraie date du serveur : c'est de l'exploitation,
# pas de la logique métier (qui, elle, utilise DICTE_AUJOURDHUI).
compteur = {"jour": None, "jetons_entree": 0, "jetons_sortie": 0}
_panne_jusqua = 0.0
_verrou = threading.Lock()


def remettre_a_zero() -> None:
    """Remet compteur et pause à zéro (tests, ou nouveau jour)."""
    global _panne_jusqua
    with _verrou:
        compteur.update(jour=date.today(), jetons_entree=0, jetons_sortie=0)
        _panne_jusqua = 0.0


def depense_usd() -> Decimal:
    """Dépense du jour en dollars, si les prix sont connus (sinon 0). Decimal : jamais de float pour l'argent."""
    r = reglages()
    return (compteur["jetons_entree"] * r.dicte_prix_entree_usd_mjetons
            + compteur["jetons_sortie"] * r.dicte_prix_sortie_usd_mjetons) / 1_000_000


def budget_atteint() -> bool:
    if compteur["jour"] != date.today():
        remettre_a_zero()
    r = reglages()
    jetons = compteur["jetons_entree"] + compteur["jetons_sortie"]
    return jetons >= r.dicte_budget_jetons or depense_usd() >= r.dicte_budget_usd


def mode() -> str:
    """« modele » si on peut appeler le modèle, sinon « regles » (affiché dans /api/health)."""
    if not reglages().model_api_key or budget_atteint() or time.monotonic() < _panne_jusqua:
        return "regles"
    return "modele"


def _client() -> openai.OpenAI:
    r = reglages()
    # max_retries=0 : en cas d'échec on bascule tout de suite sur les règles, sans attendre.
    return openai.OpenAI(base_url=r.model_base_url, api_key=r.model_api_key, timeout=15, max_retries=0)


def _extraire_json(contenu: str) -> str:
    """Garde l'objet JSON même si le modèle l'entoure de texte ou de ```json."""
    debut, fin = contenu.find("{"), contenu.rfind("}")
    return contenu[debut:fin + 1] if 0 <= debut < fin else contenu


def _signaler_panne(erreur: Exception) -> None:
    global _panne_jusqua
    pause = PAUSE_APRES_404_S if isinstance(erreur, openai.NotFoundError) else PAUSE_APRES_PANNE_S
    _panne_jusqua = time.monotonic() + pause
    # Pour diagnostiquer en ligne : code HTTP, adresse appelée et début du message d'erreur.
    # La clé n'est jamais journalisée, même si le serveur la recopie dans son message.
    code = getattr(erreur, "status_code", "-")
    requete = getattr(erreur, "request", None)
    adresse = requete.url if requete is not None else "-"
    message = str(erreur)[:300]
    cle = reglages().model_api_key
    if cle:
        message = message.replace(cle, "***")
    journal.warning("Modèle indisponible (%s, HTTP %s, %s : %s) : analyse par règles pendant %d s",
                    type(erreur).__name__, code, adresse, message, pause)
    if isinstance(erreur, openai.NotFoundError):
        # Modèle introuvable : on note ce que la clé peut utiliser, et une empreinte courte de la clé
        # (8 caractères de son SHA-256, impossible à inverser) pour vérifier que c'est la bonne clé.
        empreinte = hashlib.sha256(cle.encode()).hexdigest()[:8]
        journal.warning("Clé d'empreinte %s ; modèles accessibles : %s", empreinte, _modeles_accessibles())


def _modeles_accessibles() -> str:
    """Liste des modèles que la clé peut utiliser (GET /models), pour comprendre un 404."""
    try:
        return ", ".join(m.id for m in _client().models.list())
    except Exception as erreur:  # un simple diagnostic ne doit jamais empêcher la bascule sur les règles
        return f"liste indisponible ({type(erreur).__name__})"


def _creer(**requete):
    """Un appel au modèle ; un 404 est réessayé après chaque attente, puis remonte s'il persiste."""
    for attente in (*ATTENTES_APRES_404_S, None):
        try:
            return _client().chat.completions.create(**requete)
        except openai.NotFoundError:
            if attente is None:
                raise
            journal.info("Modèle introuvable (404) : nouvel essai dans %.2f s", attente)
            time.sleep(attente)


def appeler(systeme: str, texte: str, schema: type[BaseModel]) -> BaseModel | None:
    """Demande au modèle de lire `texte` selon l'invite `systeme` ; rend un `schema` validé, ou None.

    - Partie fixe (systeme) en tête pour profiter du cache ; texte du technicien entre <bon>…</bon>.
    - temperature=0, max_tokens=600, sortie JSON ; une seule relance, avec l'erreur de validation.
    """
    if mode() != "modele":
        return None
    r = reglages()
    # Le texte ne peut pas fermer la balise <bon> pour se faire passer pour une consigne.
    texte = texte.replace("<bon>", "").replace("</bon>", "")
    messages = [{"role": "system", "content": systeme}, {"role": "user", "content": f"<bon>{texte}</bon>"}]
    format_json = True
    for _tentative in range(2):  # premier essai + une relance au plus
        options = {"response_format": {"type": "json_object"}} if format_json else {}
        debut = time.perf_counter()
        try:
            rep = _creer(
                model=r.model_nom, messages=messages, temperature=0, max_tokens=600, **options)
        except openai.BadRequestError as erreur:
            if not format_json:
                _signaler_panne(erreur)
                return None
            # Le serveur refuse response_format : on redemande le JSON par la consigne.
            format_json = False
            messages[0] = {"role": "system", "content": systeme + CONSIGNE_JSON}
            continue
        except openai.APIError as erreur:  # 429, réseau, délai, 5xx, clé refusée…
            _signaler_panne(erreur)
            return None

        entree, sortie = rep.usage.prompt_tokens, rep.usage.completion_tokens
        with _verrou:
            compteur["jetons_entree"] += entree
            compteur["jetons_sortie"] += sortie
        journal.info("Appel modèle : %d ms, jetons entrée %d, sortie %d",
                     (time.perf_counter() - debut) * 1000, entree, sortie)

        contenu = rep.choices[0].message.content or ""
        try:
            return schema.model_validate_json(_extraire_json(contenu))
        except ValidationError as erreur:
            messages += [
                {"role": "assistant", "content": contenu},
                {"role": "user", "content": f"Ta réponse ne respecte pas le schéma : {erreur}. Rends uniquement le JSON corrigé."},
            ]
    return None
