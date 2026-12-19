"""Retrouver client, machine, pièce et contrat à partir de ce que le technicien a dit (spec 03).

« Le Comptoir » peut être 218 clients et « la plonge » une machine sans identifiant à Lyon : on rapproche
par similarité de texte (rapidfuzz), on donne un score de 0 à 1, et on pose une question quand on n'est pas sûr.
"""
import re
import unicodedata
from dataclasses import dataclass, field, replace
from datetime import date
from decimal import Decimal, InvalidOperation

from rapidfuzz import fuzz, process

from . import donnees
from .comprendre import FAMILLES, REF_PIECE, SEUIL_SUR, Lecture, PieceLue, _est_sur
from .modeles import ClientResolu, ContratResolu, MachineResolue, PieceResolue, Preuve, Resolution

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
    numero_serie: str | None = None
    dernier_controle: date | None = None   # dernier contrôle d'étanchéité (spec 07)


@dataclass(frozen=True)
class PieceCatalogue:
    ref: str
    libelle: str
    famille: str                     # préfixe de la référence : COMP, POMPE, JOINT…
    marque: str | None               # None pour les pièces universelles (-UNI-)
    prix_achat_cents: int
    prix_vente_cents: int


@dataclass
class Index:
    clients: dict[str, Client] = field(default_factory=dict)
    textes: dict[str, str] = field(default_factory=dict)                       # ref → texte de recherche
    textes_par_agence: dict[str, dict[str, str]] = field(default_factory=dict)
    noms: dict[str, str] = field(default_factory=dict)                         # ref → nom seul, normalisé
    noms_par_agence: dict[str, dict[str, str]] = field(default_factory=dict)
    machines: dict[str, list[Machine]] = field(default_factory=dict)           # client_ref → son parc
    _par_id: dict[str, Machine] = field(default_factory=dict)
    catalogue: dict[str, PieceCatalogue] = field(default_factory=dict)
    usage: dict[str, int] = field(default_factory=dict)                        # ref → nombre de poses
    usage_par_type: dict[tuple[str, str], int] = field(default_factory=dict)   # (type de machine, ref) → poses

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


def date_parc(colonne: str) -> str:
    """SQL : Paris écrit 2025-09-05, Lyon 05/09/2025 ou 05/09/25 (que TRY_CAST lirait comme l'an 5)."""
    return (f"CASE WHEN {colonne} LIKE '__/__/__' THEN try_strptime({colonne}, '%d/%m/%y')::DATE "
            f"WHEN {colonne} LIKE '%/%' THEN try_strptime({colonne}, '%d/%m/%Y')::DATE "
            f"ELSE TRY_CAST({colonne} AS DATE) END")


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
        f"""SELECT equipement_id, client_ref, agence, type, marque, modele, localisation,
                  nullif(trim(fluide), ''), charge_kg, {date_parc('date_mise_en_service')},
                  nullif(trim(contrat_id), ''), nullif(trim(numero_serie), ''),
                  {date_parc('dernier_controle_etancheite')}
           FROM parc"""
    ).fetchall():
        (eq, client_ref, agence, type_, marque, modele, localisation, fluide, charge, mise_en_service, contrat,
         numero_serie, dernier_controle) = ligne
        texte = normaliser_nom(f"{type_} {marque} {modele} {localisation}")
        machine = Machine(eq, client_ref, agence, type_, marque, modele, localisation, fluide, _decimal(charge),
                          mise_en_service, contrat, texte, numero_serie, dernier_controle)
        index.machines.setdefault(client_ref, []).append(machine)
        index._par_id[eq] = machine

    for ligne in con.execute(
        "SELECT ref, libelle, famille, nullif(trim(marque), ''), prix_achat_cents, prix_vente_cents FROM catalogue"
    ).fetchall():
        index.catalogue[ligne[0]] = PieceCatalogue(*ligne)

    # Pièces posées par type de machine (historique). DISTINCT : interventions_idf.csv contient 326 doublons d'identifiant.
    for type_, ref, poses in con.execute(
        """SELECT p.type, u.ref_piece, count(*) FROM pieces_utilisees u
           LEFT JOIN (SELECT DISTINCT id, equipement_id FROM interventions) i ON i.id = u.intervention_id
           LEFT JOIN parc p ON p.equipement_id = i.equipement_id
           GROUP BY ALL"""
    ).fetchall():
        index.usage[ref] = index.usage.get(ref, 0) + poses
        if type_:
            index.usage_par_type[(type_, ref)] = poses
    return index


# --- 1.2 Recherche : planning d'abord, puis agence, puis tous ; top 3 avec scores --------------------

# Seuils (définis dans comprendre.py, partagés avec les questions) : choix automatique si score ≥ 0,85
# et 0,1 d'avance sur le deuxième ; sinon on pose une question.
BONUS_PLANNING = 0.20     # le client (ou la machine) d'une visite du jour du technicien
PLAFOND_APPROCHANT = 84   # mode règles : un nom seulement approchant reste sous le seuil de 0,85


def nom_dans_texte(requete: str, nom: str, **_options) -> float:
    """Mode règles : 100 si le nom du client est écrit en entier dans le texte (mots entiers) ;
    sinon sa similarité partielle, plafonnée à 84 : « Pierrot Gare 4 » ressemble à « Pierrot Gare 10 »
    (93) mais n'est pas dit, il ne sera jamais choisi seul. (`_options` : paramètres passés par rapidfuzz.)"""
    if f" {nom} " in f" {requete} ":
        return 100.0
    return min(fuzz.partial_ratio(requete, nom), PLAFOND_APPROCHANT)


@dataclass(frozen=True)
class Candidat:
    ref: str
    libelle: str
    score: float              # de 0 à 1, affiché
    brut: float = 0.0         # score avant plafonnement à 1 : départage deux candidats à 1,0 grâce au planning


def choisir(candidats: list[Candidat]) -> Candidat | None:
    """Le meilleur candidat s'il est sûr (≥ 0,85 et 0,1 d'avance), sinon None : il faut poser une question."""
    return candidats[0] if _est_sur(candidats) else None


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


def _ecarter_noms_inclus(scores: dict[str, float], requete: str, noms: dict[str, str]) -> dict[str, float]:
    """Deux noms trouvés en entier dont l'un contient l'autre (« maison partage » et « maison partage ii 67 ») :
    si le plus long est lui aussi en entier dans le texte, il est plus précis ; le plus court est écarté.
    « Le Comptoir » dit seul garde tous ses candidats : « comptoir jeanne » n'est pas dans le texte."""
    requete, complets = f" {requete} ", [ref for ref, score in scores.items() if score >= 1.0]
    ecartes = {a for a in complets for b in complets
               if noms[a] != noms[b] and f" {noms[a]} " in f" {noms[b]} " and f" {noms[b]} " in requete}
    return {ref: score for ref, score in scores.items() if ref not in ecartes}


def _client_dit_en_entier(index: Index, mention: str | None, texte: str | None, visites: list,
                          agence: str) -> Candidat | None:
    """Le client dont le nom complet est écrit mot pour mot dans le bon (« Maison Événements Gare 58 »).

    Seulement les noms numérotés d'au moins trois mots : « Bar de la Mairie » est porté par plusieurs clients et
    garde sa question. Le nom le plus long l'emporte, toutes agences confondues : « Maison des Lilas Centre 52 » (Lyon) est plus
    précis que « Maison des Lilas » (Paris). Deux clients de même nom : celui du planning, puis celui de
    l'agence ; sinon None, et la recherche habituelle posera la question.
    """
    requete = f" {normaliser_nom(texte or '')} "
    trouves = [ref for ref, nom in index.noms.items() if any(c.isdigit() for c in nom) and nom.count(" ") >= 2 and f" {nom} " in requete]
    if mention:                                   # le nom doit être celui dont parle le modèle
        mots = set(normaliser_nom(mention).split())
        trouves = [ref for ref in trouves if mots & set(index.noms[ref].split())]
    if not trouves:
        return None
    longueur = max(len(index.noms[ref]) for ref in trouves)
    trouves = [ref for ref in trouves if len(index.noms[ref]) == longueur]
    if len({index.noms[ref] for ref in trouves}) > 1:
        return None
    prevus = {v.client_ref for v in visites}
    for groupe in ([r for r in trouves if r in prevus], [r for r in trouves if index.clients[r].agence == agence], trouves):
        if len(groupe) == 1:
            return Candidat(groupe[0], libelle_client(index, groupe[0]), 1.0, 1.0)
        if groupe:
            return None
    return None


def chercher_client(index: Index, mention: str | None, texte: str | None, visites: list, agence: str) -> list[Candidat]:
    """Top 3 des clients. Un nom écrit en entier passe devant ; les autres candidats restent sous le seuil."""
    candidats = _chercher_client(index, mention, texte, visites, agence)
    exact = _client_dit_en_entier(index, mention, texte, visites, agence)
    if exact is None:
        return candidats
    plafond = PLAFOND_APPROCHANT / 100
    return [exact] + [replace(c, score=min(c.score, plafond), brut=min(c.brut, plafond)) for c in candidats if c.ref != exact.ref][:2]


def _chercher_client(index: Index, mention: str | None, texte: str | None, visites: list, agence: str) -> list[Candidat]:
    """Top 3 des clients (RES-1.2, RES-2.1). On s'arrête à la première étape qui donne un choix sûr :
    1. les clients des visites du jour du technicien (bonus +0,2), 2. les clients de son agence, 3. tous.

    - Avec une mention (lue par le modèle) : token_set_ratio entre la mention et « nom enseigne ville » :
      100 si tous les mots dits sont dans la fiche. (WRatio, prévu au design, donnait 0,85 à « Maison d'Antan Bis »
      pour « Le Saigon Bis », sur le seul mot « bis ».)
    - Sans mention (mode règles) : on cherche le nom de chaque client dans tout le texte : écrit en entier,
      il vaut 1 ; seulement approchant, au plus 0,84 (nom_dans_texte). Les chaînes ont des noms très proches.
    """
    if mention and normaliser_nom(mention):
        requete, choix, choix_par_agence, scoreur = normaliser_nom(mention), index.textes, index.textes_par_agence, fuzz.token_set_ratio
    elif texte and normaliser_nom(texte):
        requete, choix, choix_par_agence, scoreur = normaliser_nom(texte), index.noms, index.noms_par_agence, nom_dans_texte
    else:
        return []

    def libelle(ref: str) -> str:
        return libelle_client(index, ref)

    scores: dict[str, float] = {}
    for v in visites:                                         # 1. planning du jour
        if v.client_ref in choix:
            scores[v.client_ref] = scoreur(requete, choix[v.client_ref]) / 100 + BONUS_PLANNING
    candidats = _top3(_ecarter_noms_inclus(scores, requete, index.noms), libelle)
    if choisir(candidats):
        return candidats
    for sous_ensemble in (choix_par_agence.get(agence, {}), choix):   # 2. agence, 3. tous
        for _, score, ref in process.extract(requete, sous_ensemble, scorer=scoreur, limit=5):
            scores[ref] = max(scores.get(ref, 0.0), score / 100)
        candidats = _top3(_ecarter_noms_inclus(scores, requete, index.noms), libelle)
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


def chercher_machine(index: Index, client_ref: str, mention: str | None, visites: list,
                     texte: str | None = None) -> list[Candidat]:
    """Top 3 des machines du parc du client (RES-2.2) : type, marque, modèle et localisation (token_set_ratio).

    Bonus +0,2 pour la machine d'une visite du jour chez ce client. Un identifiant du parc de ce client (EQ-…),
    dans la mention ou n'importe où dans le texte (« Matériel » des bons lyonnais), suffit.
    Un client qui n'a qu'une machine : c'est elle, avec 0,85, si rien d'autre n'est dit.
    """
    machines = index.machines.get(client_ref, [])
    if not machines:
        return []                     # Lyon : le parc peut manquer ; la description libre est gardée (retrouver)
    par_id = {m.equipement_id: m for m in machines}
    for eq in re.findall(r"EQ-\d{6}", f"{mention or ''} {texte or ''}"):
        if eq in par_id:
            return [Candidat(eq, libelle_machine(par_id[eq]), 1.0, 1.0)]

    prevues = {v.equipement_id for v in visites if v.client_ref == client_ref}
    requete = _requete_machine(mention) if mention else ""
    scores = {}
    for machine in machines:
        score = fuzz.token_set_ratio(requete, machine.texte) / 100 if requete else 0.0
        if not requete and len(machines) == 1:
            score = SEUIL_SUR
        scores[machine.equipement_id] = score + (BONUS_PLANNING if machine.equipement_id in prevues else 0.0)
    return _top3(scores, lambda eq: libelle_machine(par_id[eq]))


# --- 1.3 Pièces : référence dite, pièce attendue, famille + marque, universelle, la plus utilisée --------

SCORE_PIECE_ATTENDUE = 0.95      # la pièce reçue pour cette visite (« Pièce COMP-KAL-114 reçue, retour planifié »)
SCORE_SEULE_REFERENCE = 0.90     # une seule référence de la famille pour cette marque
SCORES_PLUS_UTILISEES = (0.70, 0.60, 0.50)   # plusieurs références : la plus posée sur ce type de machine, à confirmer


def familles_de(mention: str) -> list[str]:
    """« le compresso » → ["COMP"] ; « ventilo » → ["VCOND", "VEVAP", "MOTEX"] (mots du technicien, spec 02)."""
    for motif, famille in FAMILLES:
        if re.search(rf"\b(?:{motif})\b", mention, re.I):
            return famille.split("|")
    return []


def chercher_piece(index: Index, piece, machine: Machine | None, visites: list) -> list[Candidat]:
    """Top 3 des références du catalogue pour une pièce dite (RES-2.3). Prix : index.catalogue[ref]."""
    def candidat(ref: str, score: float) -> Candidat:
        return Candidat(ref, index.catalogue[ref].libelle, score, score)

    if m := REF_PIECE.search(piece.mention):                     # 1. référence dite : sûre, ou inconnue
        return [candidat(m.group(0), 1.0)] if m.group(0) in index.catalogue else []
    familles = familles_de(piece.mention)
    if not familles:
        return []

    candidats = []
    if machine:                                                  # 2. pièce attendue pour la visite du jour
        for v in visites:
            attendue = index.catalogue.get(v.piece_attendue or "")
            if v.equipement_id == machine.equipement_id and attendue and attendue.famille in familles:
                candidats.append(candidat(attendue.ref, SCORE_PIECE_ATTENDUE))

    # 3. Famille + marque de la machine ; sinon pièces universelles ; sinon toutes les marques.
    de_la_famille = [p for p in index.catalogue.values() if p.famille in familles]
    refs = [p.ref for p in de_la_famille if machine and p.marque == machine.marque]
    refs = refs or [p.ref for p in de_la_famille if "-UNI-" in p.ref] or [p.ref for p in de_la_famille]
    if len(refs) == 1:
        nouveaux = [candidat(refs[0], SCORE_SEULE_REFERENCE)]
    else:                                                        # 4. la plus posée sur ce type de machine
        type_ = machine.type if machine else None
        refs.sort(key=lambda r: (-index.usage_par_type.get((type_, r), 0), -index.usage.get(r, 0), r))
        nouveaux = [candidat(r, s) for r, s in zip(refs, SCORES_PLUS_UTILISEES)]
    deja = {c.ref for c in candidats}
    return (candidats + [c for c in nouveaux if c.ref not in deja])[:3]


# --- Tout ce qui a été retrouvé pour un bon ---------------------------------------------------------

@dataclass
class PieceRecherchee:
    lue: PieceLue                      # ce que le technicien a dit (dont « manquante »)
    candidats: list[Candidat]
    choix: Candidat | None             # None : pas sûr → question


@dataclass
class Recherche:
    """Ce que la recherche a trouvé pour un bon, avec tous les candidats (pour poser les questions).

    Les décisions ne lisent pas cet objet : elles lisent la Resolution de modeles.py (vers_resolution).
    """
    client: Candidat | None
    machine: Candidat | None
    pieces: list[PieceRecherchee]
    contrat: donnees.Contrat | None
    candidats_clients: list[Candidat]
    candidats_machines: list[Candidat]
    lecture: Lecture
    visite: donnees.Visite | None      # visite planifiée choisie par le technicien, s'il y en a une


def rechercher(con, index: Index, lecture: Lecture, texte: str, technicien, jour: date, visite=None,
               client_impose: Candidat | None = None, machine_imposee: Candidat | None = None,
               pieces_imposees: dict[int, Candidat] | None = None) -> Recherche:
    """Client, machine, pièces et contrat d'un bon (RES-1, RES-2).

    Priorité : ce qu'un humain a imposé (réponse du technicien, correction du bureau), puis la visite
    planifiée (confiance 1,0), puis la recherche (planning du jour, agence, tous).
    """
    visites = donnees.visites(con, technicien.matricule, jour)
    client_visite, machine_visite = depuis_planif(index, visite) if visite else (None, None)

    if client_impose:
        client, clients = client_impose, [client_impose]
    elif visite:
        client, clients = client_visite, [client_visite]
    else:
        clients = chercher_client(index, lecture.client_mention, texte, visites, technicien.agence)
        client = choisir(clients)

    if machine_imposee:
        machine, machines = machine_imposee, [machine_imposee]
    elif visite and client and client.ref == visite.client_ref:
        machine, machines = machine_visite, [machine_visite]
    elif client:
        machines = chercher_machine(index, client.ref, lecture.machine_mention, visites, texte)
        machine = choisir(machines)
    else:
        machine, machines = None, []

    machine_du_parc = index.machine(machine.ref) if machine else None
    pieces = []
    for i, piece in enumerate(lecture.pieces):
        if pieces_imposees and i in pieces_imposees:
            pieces.append(PieceRecherchee(piece, [pieces_imposees[i]], pieces_imposees[i]))
        else:
            candidats = chercher_piece(index, piece, machine_du_parc, visites)
            pieces.append(PieceRecherchee(piece, candidats, choisir(candidats)))
    contrat = donnees.contrat_actif(con, client.ref if client else None, machine.ref if machine else None, jour)
    return Recherche(client, machine, pieces, contrat, clients, machines, lecture, visite)


# --- 1.2 à 1.4 : la Resolution lue par les décisions (specs 04 à 09), avec ses preuves -------------

def euros(cents: int) -> str:
    """12345 → « 123,45 € » : calcul entier, jamais de float."""
    return f"{cents // 100},{cents % 100:02d} €"


def _meilleur_score(candidats: list[Candidat]) -> float:
    return candidats[0].score if candidats else 0.0


def _en_dict(candidats: list[Candidat]) -> list[dict]:
    return [{"ref": c.ref, "libelle": c.libelle, "score": c.score} for c in candidats]


def pieces_distinctes(recherche: Recherche) -> list:
    """Une même référence lue deux fois (« le compresseur… COMP-GLA-100 ») n'est qu'une pièce :
    jamais facturée ni réclamée en garantie deux fois. Les questions gardent leurs numéros."""
    vues, gardees = set(), []
    for p in recherche.pieces:
        cle = (p.choix.ref, p.lue.manquante) if p.choix else None
        if cle in vues:
            continue
        if cle:
            vues.add(cle)
        gardees.append(p)
    return gardees


def vers_resolution(recherche: Recherche, index: Index, technicien, jour: date) -> Resolution:
    """Remplit la Resolution de modeles.py à partir de la Recherche (RES-1 à RES-3).

    Un objet dont on n'est pas sûr reste vide (ref None) avec sa meilleure confiance : la décision qui en a
    besoin passe alors « à valider » au lieu de deviner. Chaque objet retrouvé cite sa preuve (fichier, clé, valeur).
    """
    lecture, visite, preuves = recherche.lecture, recherche.visite, []
    if visite:
        preuves.append(Preuve(source="interventions_planifiees.csv", cle=visite.planif_id,
                              valeur=f"visite « {visite.type} » du {jour.isoformat()} ({visite.creneau}) "
                                     f"chez {visite.client_nom}, machine {visite.equipement_id}"))

    # Client : la fiche du CRM de son agence (Sellsy à Paris, EBP à Lyon).
    client = ClientResolu(confiance=_meilleur_score(recherche.candidats_clients))
    if recherche.client:
        fiche = index.clients[recherche.client.ref]
        client = ClientResolu(ref=fiche.ref, nom=fiche.nom, enseigne=fiche.enseigne, ville=fiche.ville,
                              confiance=recherche.client.score)
        source = "clients_lyon_ebp.csv" if fiche.agence == "Vénissieux" else "clients_idf_sellsy.csv"
        preuves.append(Preuve(source=source, cle=fiche.ref, valeur=libelle_client(index, fiche.ref)))

    # Machine : la fiche du parc ; à Lyon, souvent hors parc, on garde la description du technicien (RES-2.2).
    du_parc = index.machine(recherche.machine.ref) if recherche.machine else None
    if du_parc:
        m = du_parc
        # Charge en fluide : celle du parc ; si elle manque, celle que le technicien a lue sur la plaque.
        charge = m.charge_kg if m.charge_kg is not None else lecture.charge_kg
        machine = MachineResolue(id=m.equipement_id, libelle=libelle_machine(m), type=m.type, marque=m.marque,
                                 modele=m.modele, localisation=m.localisation,
                                 date_mise_en_service=m.date_mise_en_service, numero_serie=m.numero_serie,
                                 fluide=m.fluide or lecture.fluide, charge_kg=charge,
                                 dernier_controle=m.dernier_controle, confiance=recherche.machine.score)
        preuves.append(Preuve(source="parc_equipements.csv", cle=m.equipement_id,
                              valeur=f"{m.type} {m.marque} {m.modele}, n° de série {m.numero_serie or '—'}, "
                                     f"mise en service {m.date_mise_en_service or '—'}, "
                                     f"fluide {m.fluide or 'aucun'}, charge {m.charge_kg if m.charge_kg is not None else 'non renseignée'}"))
        if m.charge_kg is None and lecture.charge_kg is not None:
            preuves.append(Preuve(source="bon dicté", cle=m.equipement_id,
                                  valeur=f"charge lue sur la plaque : {lecture.charge_kg} kg"))
    elif recherche.machine:     # machine de la visite absente du parc : on garde son identifiant
        machine = MachineResolue(id=recherche.machine.ref, libelle=recherche.machine.libelle,
                                 confiance=recherche.machine.score)
    else:
        machine = MachineResolue(libelle=lecture.machine_mention, fluide=lecture.fluide, charge_kg=lecture.charge_kg,
                                 confiance=_meilleur_score(recherche.candidats_machines) if recherche.client else 0.0)

    # Pièces : référence et prix du catalogue ; « manquante » = à commander, pas posée (donc pas facturée).
    pieces = []
    for p in pieces_distinctes(recherche):
        cat = index.catalogue.get(p.choix.ref) if p.choix else None
        if cat:
            pieces.append(PieceResolue(ref=cat.ref, libelle=cat.libelle, famille=cat.famille, marque=cat.marque,
                                       prix_achat_cents=cat.prix_achat_cents, prix_vente_cents=cat.prix_vente_cents,
                                       quantite=p.lue.quantite, manquante=p.lue.manquante, confiance=p.choix.score))
            preuves.append(Preuve(source="catalogue_pieces.csv", cle=cat.ref,
                                  valeur=f"{cat.libelle} — achat {euros(cat.prix_achat_cents)}, "
                                         f"vente {euros(cat.prix_vente_cents)}"))
        else:
            pieces.append(PieceResolue(libelle=p.lue.mention, quantite=p.lue.quantite, manquante=p.lue.manquante,
                                       confiance=_meilleur_score(p.candidats)))

    # Contrat actif (spec 01). Il se lit sur le client, ou sur la machine si elle est au parc :
    # il n'est donc jamais plus sûr qu'eux.
    if not recherche.client:
        confiance_contrat = 0.0
    elif recherche.machine:
        confiance_contrat = min(recherche.client.score, recherche.machine.score)
    elif index.machines.get(recherche.client.ref):    # machine du parc pas tranchée : son contrat peut différer
        confiance_contrat = min(recherche.client.score, _meilleur_score(recherche.candidats_machines))
    else:                                              # client sans parc : c'est le contrat du client
        confiance_contrat = recherche.client.score
    c = recherche.contrat
    contrat = ContratResolu(id=c.id if c else None, formule=c.formule if c else None,
                            source=c.source if c else None, confiance=confiance_contrat)
    if c:
        preuves.append(Preuve(source="contrats_maintenance.csv", cle=c.id,
                              valeur=f"{c.formule}, client {c.client_ref}, du {c.date_debut} "
                                     f"au {c.date_fin or 'sans date de fin'}"
                                     + (f", lié à la machine {machine.id}" if c.source == "machine" else "")))

    if lecture.client_absent:
        type_intervention = "client_absent"
    elif visite:
        type_intervention = visite.type
    else:
        type_intervention = lecture.type_visite or "depannage"

    return Resolution(agence=technicien.agence, type_intervention=type_intervention, date=jour,
                      priorite=visite.priorite if visite else "P2", client=client, machine=machine, pieces=pieces,
                      contrat=contrat, preuves=preuves,
                      candidats={"client": _en_dict(recherche.candidats_clients),
                                 "machine": _en_dict(recherche.candidats_machines),
                                 "pieces": [_en_dict(p.candidats) for p in recherche.pieces]})


def retrouver(con, index: Index, lecture: Lecture, texte: str, technicien, jour: date, visite=None,
              client_impose: Candidat | None = None, machine_imposee: Candidat | None = None,
              pieces_imposees: dict[int, Candidat] | None = None) -> Resolution:
    """Point d'entrée de la spec 03 : rechercher, puis remplir la Resolution lue par les décisions."""
    recherche = rechercher(con, index, lecture, texte, technicien, jour, visite,
                           client_impose, machine_imposee, pieces_imposees)
    return vers_resolution(recherche, index, technicien, jour)
