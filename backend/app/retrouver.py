"""Retrouver client, machine, pièce et contrat à partir de ce que le technicien a dit (spec 03).

« Le Comptoir » peut être 218 clients et « la plonge » une machine sans identifiant à Lyon : on rapproche
par similarité de texte (rapidfuzz), on donne un score de 0 à 1, et on pose une question quand on n'est pas sûr.
"""
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation

from rapidfuzz import fuzz, process

# --- 1.1 Index de recherche, construit une fois au démarrage -------------------------------------

# Mots qui n'aident pas à distinguer deux clients (formes juridiques, articles).
MOTS_VIDES = {"sarl", "sas", "sasu", "eurl", "sa", "le", "la", "les", "l", "de", "du", "des", "d", "et"}


def normaliser_nom(texte: str | None) -> str:
    """« SARL Le Comptoir de Jeanne » → « comptoir jeanne » : minuscules, sans accents ni mots vides."""
    if not texte:
        return ""
    sans_accents = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    mots = re.split(r"[^a-z0-9]+", sans_accents.lower())
    return " ".join(m for m in mots if m and m not in MOTS_VIDES)


@dataclass(frozen=True)
class Client:
    ref: str
    nom: str
    enseigne: str | None
    ville: str | None
    agence: str


@dataclass(frozen=True)
class Machine:
    equipement_id: str
    client_ref: str
    agence: str
    type: str
    marque: str
    modele: str
    localisation: str
    fluide: str | None
    charge_kg: Decimal | None        # None : pas renseignée (à lire sur la plaque)
    date_mise_en_service: date | None
    contrat_id: str | None
    texte: str                       # type + marque + modèle + localisation, normalisés


@dataclass
class Index:
    clients: dict[str, Client] = field(default_factory=dict)
    textes: dict[str, str] = field(default_factory=dict)                       # ref → texte de recherche
    textes_par_agence: dict[str, dict[str, str]] = field(default_factory=dict)
    noms: dict[str, str] = field(default_factory=dict)                         # ref → nom seul, normalisé
    noms_par_agence: dict[str, dict[str, str]] = field(default_factory=dict)
    machines: dict[str, list[Machine]] = field(default_factory=dict)           # client_ref → son parc
    _par_id: dict[str, Machine] = field(default_factory=dict)

    def machine(self, equipement_id: str | None) -> Machine | None:
        return self._par_id.get(equipement_id or "")


def _decimal(texte: str | None) -> Decimal | None:
    """« 12.34 » (Paris) ou « 0,74 » (Lyon) → Decimal exact ; vide → None."""
    if not texte or not texte.strip():
        return None
    try:
        return Decimal(texte.strip().replace(",", "."))
    except InvalidOperation:
        return None


def construire_index(con) -> Index:
    index = Index()
    for ref, nom, enseigne, ville, agence in con.execute(
        "SELECT ref, nom, enseigne, ville, agence FROM clients"
    ).fetchall():
        index.clients[ref] = Client(ref, nom, enseigne, ville, agence)
        texte = " ".join(filter(None, (normaliser_nom(nom), normaliser_nom(enseigne), normaliser_nom(ville))))
        index.textes[ref] = texte
        index.textes_par_agence.setdefault(agence, {})[ref] = texte
        index.noms[ref] = normaliser_nom(nom)
        index.noms_par_agence.setdefault(agence, {})[ref] = index.noms[ref]

    for ligne in con.execute(
        """SELECT equipement_id, client_ref, agence, type, marque, modele, localisation,
                  nullif(trim(fluide), ''), charge_kg, TRY_CAST(date_mise_en_service AS DATE),
                  nullif(trim(contrat_id), '')
           FROM parc"""
    ).fetchall():
        eq, client_ref, agence, type_, marque, modele, localisation, fluide, charge, mise_en_service, contrat = ligne
        texte = normaliser_nom(f"{type_} {marque} {modele} {localisation}")
        machine = Machine(eq, client_ref, agence, type_, marque, modele, localisation, fluide, _decimal(charge),
                          mise_en_service, contrat, texte)
        index.machines.setdefault(client_ref, []).append(machine)
        index._par_id[eq] = machine
    return index


# --- 1.2 Recherche : planning d'abord, puis agence, puis tous ; top 3 avec scores --------------------

SEUIL_SCORE = 0.85        # choix automatique seulement au-dessus…
SEUIL_ECART = 0.10        # … et avec 0,1 d'avance sur le deuxième ; sinon on pose une question
BONUS_PLANNING = 0.20     # le client (ou la machine) d'une visite du jour du technicien


@dataclass(frozen=True)
class Candidat:
    ref: str
    libelle: str
    score: float              # de 0 à 1, affiché
    brut: float = 0.0         # score avant plafonnement à 1 : départage deux candidats à 1,0 grâce au planning


def choisir(candidats: list[Candidat]) -> Candidat | None:
    """Le meilleur candidat s'il est sûr (≥ 0,85 et 0,1 d'avance), sinon None : il faut poser une question."""
    if not candidats or candidats[0].brut < SEUIL_SCORE:
        return None
    if len(candidats) > 1 and round(candidats[0].brut - candidats[1].brut, 2) < SEUIL_ECART:
        return None
    return candidats[0]


def _top3(scores: dict[str, float], libelle) -> list[Candidat]:
    meilleurs = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    return [Candidat(ref, libelle(ref), round(min(brut, 1.0), 2), round(brut, 2)) for ref, brut in meilleurs]


def libelle_client(index: Index, ref: str) -> str:
    c = index.clients[ref]
    return f"{c.nom} ({c.ville})" if c.ville else c.nom


def libelle_machine(machine: Machine) -> str:
    return f"{machine.type} {machine.marque} — {machine.localisation}"


def depuis_planif(index: Index, visite) -> tuple[Candidat, Candidat]:
    """Bon lié à une visite planifiée : son client et sa machine, confiance 1,0 (RES-1.1)."""
    client = Candidat(visite.client_ref, libelle_client(index, visite.client_ref), 1.0, 1.0)
    machine = index.machine(visite.equipement_id)
    libelle = libelle_machine(machine) if machine else visite.equipement_id
    return client, Candidat(visite.equipement_id, libelle, 1.0, 1.0)


def chercher_client(index: Index, mention: str | None, texte: str | None, visites: list, agence: str) -> list[Candidat]:
    """Top 3 des clients (RES-1.2, RES-2.1). On s'arrête à la première étape qui donne un choix sûr :
    1. les clients des visites du jour du technicien (bonus +0,2), 2. les clients de son agence, 3. tous.

    - Avec une mention (lue par le modèle) : token_set_ratio entre la mention et « nom enseigne ville » :
      100 si tous les mots dits sont dans la fiche. (WRatio, prévu au design, donnait 0,85 à « Maison d'Antan Bis »
      pour « Le Saigon Bis », sur le seul mot « bis ».)
    - Sans mention (mode règles) : on cherche le nom de chaque client dans tout le texte (partial_ratio).
    """
    if mention and normaliser_nom(mention):
        requete, choix, choix_par_agence, scoreur = normaliser_nom(mention), index.textes, index.textes_par_agence, fuzz.token_set_ratio
    elif texte and normaliser_nom(texte):
        requete, choix, choix_par_agence, scoreur = normaliser_nom(texte), index.noms, index.noms_par_agence, fuzz.partial_ratio
    else:
        return []

    def libelle(ref: str) -> str:
        return libelle_client(index, ref)

    scores: dict[str, float] = {}
    for v in visites:                                         # 1. planning du jour
        if v.client_ref in choix:
            scores[v.client_ref] = scoreur(requete, choix[v.client_ref]) / 100 + BONUS_PLANNING
    candidats = _top3(scores, libelle)
    if choisir(candidats):
        return candidats
    for sous_ensemble in (choix_par_agence.get(agence, {}), choix):   # 2. agence, 3. tous
        for _, score, ref in process.extract(requete, sous_ensemble, scorer=scoreur, limit=5):
            scores[ref] = max(scores.get(ref, 0.0), score / 100)
        candidats = _top3(scores, libelle)
        if choisir(candidats):
            return candidats
    return candidats


# Jargon des techniciens → mots de la fiche machine du parc.
SYNONYMES_MACHINES = [
    (r"plonge|lave[- ]?verres?", "lave vaisselle"),
    (r"\bcf\b", "chambre froide"),
    (r"frigo", "armoire refrigeree"),
    (r"glace\b", "machine a glacons"),
    (r"\bgroupe\b", "groupe condensation"),
    (r"piano", "fourneau"),
]


def _requete_machine(mention: str) -> str:
    requete = normaliser_nom(mention)
    for motif, mots in SYNONYMES_MACHINES:
        requete = re.sub(motif, mots, requete)      # « plonge » → « lave vaisselle »
    return requete


def chercher_machine(index: Index, client_ref: str, mention: str | None, visites: list) -> list[Candidat]:
    """Top 3 des machines du parc du client (RES-2.2) : type, marque, modèle et localisation (token_set_ratio).

    Bonus +0,2 pour la machine d'une visite du jour chez ce client. Un identifiant dit (EQ-…) suffit.
    Un client qui n'a qu'une machine : c'est elle, avec 0,85, si rien d'autre n'est dit.
    """
    machines = index.machines.get(client_ref, [])
    if not machines:
        return []                     # Lyon : le parc peut manquer ; la description libre est gardée (retrouver)
    par_id = {m.equipement_id: m for m in machines}
    if mention and (m := re.search(r"EQ-\d{6}", mention)) and m.group(0) in par_id:
        return [Candidat(m.group(0), libelle_machine(par_id[m.group(0)]), 1.0, 1.0)]

    prevues = {v.equipement_id for v in visites if v.client_ref == client_ref}
    requete = _requete_machine(mention) if mention else ""
    scores = {}
    for machine in machines:
        score = fuzz.token_set_ratio(requete, machine.texte) / 100 if requete else 0.0
        if not requete and len(machines) == 1:
            score = SEUIL_SCORE
        scores[machine.equipement_id] = score + (BONUS_PLANNING if machine.equipement_id in prevues else 0.0)
    return _top3(scores, lambda eq: libelle_machine(par_id[eq]))
