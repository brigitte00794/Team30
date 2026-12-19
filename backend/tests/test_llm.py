"""Spec 02 — tâche 1.1 : llm.py — sortie JSON validée, une relance au plus, budget, bascule (CMP-1.4, CMP-1.5)."""
import hashlib
import logging
from types import SimpleNamespace

import httpx2
import openai
import pytest
from pydantic import BaseModel

from backend.app import config, llm


class Lecture(BaseModel):   # petit schéma de test
    duree_sur_site_min: int | None


class FauxClient:
    """Imite client.chat.completions.create : rend les réponses prévues, dans l'ordre, et garde les appels."""

    def __init__(self, *reponses):
        self.reponses = list(reponses)
        self.appels = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.appels.append(kwargs)
        r = self.reponses.pop(0)
        if isinstance(r, Exception):
            raise r
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=r))],
                               usage=SimpleNamespace(prompt_tokens=100, completion_tokens=20))


@pytest.fixture
def avec_cle(monkeypatch):
    monkeypatch.setenv("MODEL_API_KEY", "cle-secrete-de-test")
    config.reglages.cache_clear()
    llm.remettre_a_zero()
    yield
    config.reglages.cache_clear()
    llm.remettre_a_zero()


def brancher(monkeypatch, faux):
    monkeypatch.setattr(llm, "_client", lambda: faux)
    return faux


def test_sans_cle_pas_d_appel_et_mode_regles(monkeypatch):
    monkeypatch.delenv("MODEL_API_KEY", raising=False)
    config.reglages.cache_clear()
    faux = brancher(monkeypatch, FauxClient('{"duree_sur_site_min": 80}'))
    assert llm.mode() == "regles"
    assert llm.appeler("système", "1 h 20 sur place", Lecture) is None
    assert faux.appels == []


def test_reponse_valide_et_forme_de_l_appel(avec_cle, monkeypatch):
    faux = brancher(monkeypatch, FauxClient('{"duree_sur_site_min": 80}'))
    assert llm.appeler("SYSTÈME FIXE", "1 h 20 sur place", Lecture) == Lecture(duree_sur_site_min=80)
    appel = faux.appels[0]
    assert appel["model"] == "muse-spark-1.3" and appel["temperature"] == 0 and appel["max_tokens"] == 600
    assert appel["response_format"] == {"type": "json_object"}
    # Partie fixe en tête (cache) ; le texte du technicien est une donnée entre <bon>…</bon>.
    assert appel["messages"][0] == {"role": "system", "content": "SYSTÈME FIXE"}
    assert appel["messages"][1] == {"role": "user", "content": "<bon>1 h 20 sur place</bon>"}
    assert llm.compteur["jetons_entree"] == 100 and llm.compteur["jetons_sortie"] == 20


def test_une_seule_relance_avec_l_erreur_de_validation(avec_cle, monkeypatch):
    faux = brancher(monkeypatch, FauxClient('{"duree_sur_site_min": "beaucoup"}', '{"duree_sur_site_min": 80}'))
    assert llm.appeler("s", "t", Lecture) == Lecture(duree_sur_site_min=80)
    assert len(faux.appels) == 2
    relance = faux.appels[1]["messages"][-1]["content"]
    assert "duree_sur_site_min" in relance   # l'erreur de validation est renvoyée au modèle


def test_deux_reponses_invalides_donnent_none(avec_cle, monkeypatch):
    faux = brancher(monkeypatch, FauxClient("pas du json", "toujours pas", '{"duree_sur_site_min": 1}'))
    assert llm.appeler("s", "t", Lecture) is None
    assert len(faux.appels) == 2   # jamais plus d'une relance


def test_json_entoure_de_texte_est_accepte(avec_cle, monkeypatch):
    brancher(monkeypatch, FauxClient('Voici : ```json\n{"duree_sur_site_min": 45}\n```'))
    assert llm.appeler("s", "t", Lecture) == Lecture(duree_sur_site_min=45)


def test_response_format_refuse_on_redemande_sans(avec_cle, monkeypatch):
    requete = httpx2.Request("POST", "https://api.meta.ai/v1/chat/completions")
    refus = openai.BadRequestError("response_format non supporté", response=httpx2.Response(400, request=requete), body=None)
    faux = brancher(monkeypatch, FauxClient(refus, '{"duree_sur_site_min": 80}'))
    assert llm.appeler("s", "t", Lecture) == Lecture(duree_sur_site_min=80)
    assert "response_format" not in faux.appels[1]
    assert "JSON" in faux.appels[1]["messages"][0]["content"]


@pytest.mark.parametrize("erreur", [
    openai.RateLimitError("429", response=httpx2.Response(429, request=httpx2.Request("POST", "https://api.meta.ai/v1")), body=None),
    openai.APIConnectionError(request=httpx2.Request("POST", "https://api.meta.ai/v1")),
])
def test_panne_de_l_api_bascule_en_mode_regles(avec_cle, monkeypatch, erreur):
    faux = brancher(monkeypatch, FauxClient(erreur, '{"duree_sur_site_min": 80}'))
    assert llm.appeler("s", "t", Lecture) is None
    assert llm.mode() == "regles"                    # visible dans /api/health
    assert llm.appeler("s", "t", Lecture) is None    # pendant la pause, on n'insiste pas
    assert len(faux.appels) == 1


def test_budget_du_jour_atteint(avec_cle, monkeypatch):
    monkeypatch.setenv("DICTE_BUDGET_JETONS", "100")
    config.reglages.cache_clear()
    faux = brancher(monkeypatch, FauxClient('{"duree_sur_site_min": 80}', '{"duree_sur_site_min": 80}'))
    assert llm.appeler("s", "t", Lecture) is not None   # 120 jetons consommés
    assert llm.mode() == "regles"
    assert llm.appeler("s", "t", Lecture) is None
    assert len(faux.appels) == 1


def test_budget_en_dollars_si_les_prix_sont_connus(avec_cle, monkeypatch):
    # 100 jetons d'entrée à 1 000 000 $/Mjeton = 100 $ > 20 $ de budget.
    monkeypatch.setenv("DICTE_PRIX_ENTREE_USD_MJETONS", "1000000")
    config.reglages.cache_clear()
    brancher(monkeypatch, FauxClient('{"duree_sur_site_min": 80}'))
    llm.appeler("s", "t", Lecture)
    assert llm.mode() == "regles"


def test_la_cle_n_est_jamais_journalisee(avec_cle, monkeypatch, caplog):
    brancher(monkeypatch, FauxClient('{"duree_sur_site_min": 80}'))
    with caplog.at_level(logging.DEBUG):
        llm.appeler("s", "t", Lecture)
    assert "jetons" in caplog.text                   # durée et jetons journalisés
    assert "cle-secrete-de-test" not in caplog.text


def test_panne_journalisee_avec_code_et_message_sans_la_cle(avec_cle, monkeypatch, caplog):
    # Pour diagnostiquer en ligne : code HTTP, adresse appelée et début du message, jamais la clé.
    requete = httpx2.Request("POST", "https://api.meta.ai/v1/chat/completions")
    introuvable = openai.NotFoundError("Model muse-spark-1.3 not found for key cle-secrete-de-test",
                                       response=httpx2.Response(404, request=requete), body=None)
    sans_attente(monkeypatch)
    brancher(monkeypatch, FauxClient(*[introuvable] * 5))   # 1 essai + 4 nouveaux essais
    with caplog.at_level(logging.WARNING):
        assert llm.appeler("s", "t", Lecture) is None
    assert "404" in caplog.text and "Model muse-spark-1.3 not found" in caplog.text
    assert "https://api.meta.ai/v1/chat/completions" in caplog.text
    assert "cle-secrete-de-test" not in caplog.text


def test_modele_introuvable_journalise_les_modeles_accessibles(avec_cle, monkeypatch, caplog):
    # Sur un 404, on journalise ce que la clé peut utiliser (GET /models) et une empreinte courte de la clé,
    # pour vérifier en ligne que c'est la bonne clé, sans jamais l'écrire.
    requete = httpx2.Request("POST", "https://api.meta.ai/v1/chat/completions")
    introuvable = openai.NotFoundError("The requested model was not found.",
                                       response=httpx2.Response(404, request=requete), body=None)
    sans_attente(monkeypatch)
    faux = brancher(monkeypatch, FauxClient(*[introuvable] * 5))
    faux.models = SimpleNamespace(list=lambda: [SimpleNamespace(id="muse-spark-1.2"), SimpleNamespace(id="muse-ember-1.1")])
    with caplog.at_level(logging.WARNING):
        assert llm.appeler("s", "t", Lecture) is None
    assert "muse-spark-1.2, muse-ember-1.1" in caplog.text
    assert hashlib.sha256(b"cle-secrete-de-test").hexdigest()[:8] in caplog.text
    assert "cle-secrete-de-test" not in caplog.text


def introuvable():
    requete = httpx2.Request("POST", "https://api.meta.ai/v1/chat/completions")
    return openai.NotFoundError("The requested model was not found.",
                                response=httpx2.Response(404, request=requete), body=None)


def sans_attente(monkeypatch):
    """Remplace time.sleep : les tests ne dorment pas, et on garde les attentes demandées."""
    attentes = []
    monkeypatch.setattr(llm.time, "sleep", attentes.append)
    return attentes


def test_404_passager_on_reessaie_et_ca_passe(avec_cle, monkeypatch):
    # Meta rend parfois un 404 « modèle introuvable » passager : on réessaie avant de conclure à une panne.
    attentes = sans_attente(monkeypatch)
    faux = brancher(monkeypatch, FauxClient(introuvable(), introuvable(), '{"duree_sur_site_min": 80}'))
    assert llm.appeler("s", "t", Lecture) == Lecture(duree_sur_site_min=80)
    assert len(faux.appels) == 3
    assert attentes == [0.15, 0.4]
    assert llm.mode() == "modele"


def test_404_persistant_cinq_essais_puis_regles(avec_cle, monkeypatch):
    attentes = sans_attente(monkeypatch)
    faux = brancher(monkeypatch, FauxClient(*[introuvable() for _ in range(6)]))
    assert llm.appeler("s", "t", Lecture) is None
    assert len(faux.appels) == 5                      # 1 essai + 4 nouveaux essais, jamais plus
    assert attentes == [0.15, 0.4, 0.9, 1.8]          # 3,25 s d'attente au plus
    assert llm.mode() == "regles"


def test_les_appels_au_modele_apparaissent_dans_le_journal_en_ligne():
    # Sans réglage, Python n'écrit que les avertissements : la durée et les jetons de chaque appel
    # (et les nouveaux essais après un 404) n'apparaîtraient pas dans les journaux de Railway.
    from backend.app import main  # noqa: F401  (main règle le journal au démarrage)
    assert logging.getLogger("dicte.llm").getEffectiveLevel() <= logging.INFO

def test_404_persistant_pause_longue(avec_cle, monkeypatch):
    # Un 404 qui résiste aux nouveaux essais ne se règle pas en une minute : on laisse le modèle de côté
    # 30 minutes, pour que les bons restent rapides et que /api/health affiche « regles ».
    sans_attente(monkeypatch)
    brancher(monkeypatch, FauxClient(*[introuvable() for _ in range(5)]))
    assert llm.appeler("s", "t", Lecture) is None
    maintenant = llm.time.monotonic()
    monkeypatch.setattr(llm.time, "monotonic", lambda: maintenant + 29 * 60)
    assert llm.mode() == "regles"
    monkeypatch.setattr(llm.time, "monotonic", lambda: maintenant + 31 * 60)
    assert llm.mode() == "modele"