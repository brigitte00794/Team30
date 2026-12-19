"""Orchestration d'un bon (spec 10) : comprendre → retrouver → décider → questions, puis la file « à valider ».

L'agent traite seul les cas clairs (issue « valide » → statut « auto ») ; tout le reste attend un humain.
Les décisions elles-mêmes (montants, garanties…) sont calculées par backend/app/decisions/ (specs 04 à 09),
jamais par le modèle.
"""
import csv
import importlib
import io
import logging
import threading
from dataclasses import dataclass, field
from datetime import date, datetime

from . import donnees
from .comprendre import (MAX_QUESTIONS, CitationLue, Lecture, Question, comprendre, construire_questions,
                         lire_reponse, questions_a_poser)
from .config import reglages
from .modeles import Bon, Decision, Resolution
from .retrouver import (Candidat, Index, Recherche, libelle_client, libelle_machine, normaliser_nom, pieces_distinctes,
                        rechercher, vers_resolution)

journal = logging.getLogger("dicte.validation")

# Décisions prévues (design de la spec 10) : (type, module de backend/app/decisions/, fonction).
DECISIONS_PREVUES = [
    ("facture", "facture", "decider_facture"),
    ("garantie", "garantie", "decider_garantie"),
    ("piece_retour", "piece", "decider_piece"),
    ("fluides", "fluides", "decider_fluides"),
    ("contrat", "vente", "decider_contrat"),
    ("devis", "vente", "decider_devis"),
    ("message_client", "message", "decider_message"),
]


def _decisions_disponibles() -> list:
    """Les fonctions de décision présentes dans backend/app/decisions/. Une absente est signalée, jamais simulée."""
    trouvees = []
    for type_, module, nom in DECISIONS_PREVUES:
        try:
            fonction = getattr(importlib.import_module(f".decisions.{module}", __package__), nom)
        except ModuleNotFoundError as erreur:
            journal.warning("Décision « %s » pas encore disponible (%s)", type_, erreur.name)
            continue
        except (ImportError, AttributeError):
            journal.exception("Décision « %s » impossible à charger", type_)
            continue
        trouvees.append((type_, fonction))
    return trouvees


DECISIONS = _decisions_disponibles()


def decision_erreur(type_: str, bon_id: str, erreur: Exception) -> Decision:
    """Une décision qui plante devient « à valider » ; les autres continuent (VAL-1.4)."""
    return Decision(id="?", bon_id=bon_id, type=type_, issue="a_valider", titre="Erreur de calcul, à vérifier",
                    montant_cents=None, motif=f"Le calcul a échoué ({type(erreur).__name__} : {erreur}). "
                                              "Un humain doit vérifier ce point.")


def lire_stock(con, technicien: str, ref: str) -> dict[str, int]:
    """Stock réel d'une pièce : camion du technicien, deux magasins, seuil (spec 06)."""
    def un(sql: str, *args) -> tuple:
        return con.execute(sql, list(args)).fetchone() or (0, 0, 0)
    camion, cible = un("""SELECT coalesce(sum(TRY_CAST(quantite AS INT)), 0),
                                 coalesce(max(TRY_CAST(quantite_cible_kit AS INT)), 0)
                          FROM stock_vehicules WHERE technicien = ? AND ref = ?""", technicien, ref)[:2]
    idf, lyon, seuil = un("""SELECT TRY_CAST(stock_gennevilliers AS INT), TRY_CAST(stock_venissieux AS INT),
                                    TRY_CAST(seuil_reappro AS INT) FROM stock_magasins WHERE ref = ?""", ref)
    return {"camion": int(camion), "quantite_cible_kit": int(cible), "stock_gennevilliers": idf or 0,
            "stock_venissieux": lyon or 0, "seuil_reappro": seuil or 0}


def traiter(bon: Bon, resolution: Resolution | None, jour: date, trop_de_questions: bool = False,
            con=None) -> list[Decision]:
    """Appelle toutes les décisions du bon et fixe leur statut (VAL-1.1, VAL-1.2, VAL-1.4, CMP-2.4)."""
    sorties = []
    for type_, decider in DECISIONS:
        try:
            options = {}
            if con is not None and type_ == "piece_retour":
                options["chercher_stock"] = lambda technicien, ref: lire_stock(con, technicien, ref)
            resultat = decider(bon, resolution, jour, **options)
            sorties += resultat if isinstance(resultat, list) else [resultat] if resultat else []
        except Exception as erreur:   # une décision ne doit jamais faire tomber les autres
            journal.exception("Décision « %s » en erreur sur %s", type_, bon.id)
            sorties.append(decision_erreur(type_, bon.id, erreur))

    finales = []
    for i, decision in enumerate(sorties, 1):
        maj = {"id": f"{bon.id}-D{i}", "bon_id": bon.id}
        if trop_de_questions and decision.issue == "valide":
            maj["issue"] = "a_valider"
            maj["motif"] = decision.motif + " — À valider : plus de deux questions restaient ouvertes sur ce bon."
        # On ne sait pas si c'est réparé : aucune facture ne part seule, un humain regarde.
        if (decision.type == "facture" and decision.issue == "valide" and bon.resultat is None
                and resolution is not None and resolution.type_intervention in ("depannage", "revisite")):
            maj["issue"] = "a_valider"
            maj["motif"] = decision.motif + " — À valider : le technicien n'a pas dit si c'est réparé."
        # Plus d'une journée de travail sur place : la facture attend qu'un humain lise l'explication.
        if decision.type == "facture" and decision.issue == "valide" and (bon.duree_sur_site_min or 0) > 8 * 60:
            maj["issue"] = "a_valider"
            maj["motif"] = maj.get("motif", decision.motif) + " — À valider : plus de 8 h sur place."
        maj["statut"] = "auto" if maj.get("issue", decision.issue) == "valide" else "en_attente"
        finales.append(decision.model_copy(update=maj))
    return finales


# --- Registre en mémoire (une démo n'a pas besoin de persistance longue) ---------------------------

class Introuvable(LookupError):
    """Bon, décision, question, technicien ou visite inconnus → 404."""


class Interdit(Exception):
    """Action refusée par une règle (décision bloquée) → 409."""


@dataclass
class Dossier:
    """Tout ce qu'on sait d'un bon : de quoi répondre aux questions et tout recalculer après une correction."""
    id: str
    technicien: object                 # donnees.Technicien
    jour: date
    texte: str
    lecture: Lecture
    visite: object | None = None       # donnees.Visite choisie par le technicien
    client_impose: Candidat | None = None          # réponse du technicien ou correction du bureau
    machine_imposee: Candidat | None = None
    pieces_imposees: dict[int, Candidat] = field(default_factory=dict)
    repondues: set[str] = field(default_factory=set)
    bon: Bon | None = None
    recherche: Recherche | None = None
    questions: list[Question] = field(default_factory=list)   # toutes les questions utiles restantes
    decisions: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Entree:
    """Une ligne du journal (VAL-2.3). Figée : une fois écrite, elle ne change plus."""
    quand: str                 # heure réelle du serveur (exploitation, pas logique métier)
    qui: str                   # matricule du technicien, ou « bureau » (pas de connexion en démo, SOC-1.3)
    action: str                # creer_bon, repondre, approuver, refuser, corriger
    cible: str                 # bon ou décision
    avant: dict | None
    apres: dict | None
    detail: object = None      # motif du refus, champs corrigés, réponse donnée


class Registre:
    def __init__(self) -> None:
        self.bons: dict[str, Dossier] = {}
        self.decisions: dict[str, Decision] = {}
        self._journal: list[Entree] = []     # ajout seul : aucune méthode ne retire ni ne remplace une entrée
        self._compteur = 0
        self._verrou = threading.Lock()

    @property
    def journal(self) -> tuple[Entree, ...]:
        """Lecture seule : une copie figée du journal."""
        return tuple(self._journal)

    def noter(self, qui: str, action: str, cible: str, avant: dict | None, apres: dict | None, detail=None) -> None:
        entree = Entree(datetime.now().isoformat(timespec="seconds"), qui, action, cible, avant, apres, detail)
        with self._verrou:
            self._journal.append(entree)

    def nouvel_id(self) -> str:
        with self._verrou:
            self._compteur += 1
            return f"BON-{self._compteur:04d}"

    def enregistrer(self, dossier: Dossier, decisions: list[Decision]) -> None:
        with self._verrou:
            for ancienne in dossier.decisions:
                self.decisions.pop(ancienne, None)
            dossier.decisions = [d.id for d in decisions]
            self.decisions.update({d.id: d for d in decisions})
            self.bons[dossier.id] = dossier

    def remplacer(self, decision: Decision) -> Decision:
        with self._verrou:
            self.decisions[decision.id] = decision
        return decision


registre = Registre()


def _etat_decision(d: Decision) -> dict:
    return {"statut": d.statut, "issue": d.issue, "montant_cents": d.montant_cents}


def _etat_bon(bon: Bon) -> dict:
    return {"client": bon.client.ref, "machine": bon.machine.id, "pieces": [p.ref for p in bon.pieces],
            "duree_sur_site_min": bon.duree_sur_site_min}


# --- Un bon, de bout en bout ------------------------------------------------------------------------

def assembler_bon(bon_id: str, technicien, jour: date, texte: str, lecture: Lecture, recherche: Recherche,
                  index: Index) -> Bon:
    """Le Bon de CONTRAT-API : ce qui est retrouvé avec sa confiance, sinon ce que le technicien a dit."""
    def meilleur_score(candidats) -> float:
        return candidats[0].score if candidats else 0.0

    if recherche.client:
        client = {"ref": recherche.client.ref, "nom": index.clients[recherche.client.ref].nom,
                  "confiance": recherche.client.score}
    else:
        client = {"ref": None, "nom": lecture.client_mention, "confiance": meilleur_score(recherche.candidats_clients)}

    machine_du_parc = index.machine(recherche.machine.ref) if recherche.machine else None
    if recherche.machine:
        machine = {"id": recherche.machine.ref, "libelle": recherche.machine.libelle,
                   "marque": machine_du_parc.marque if machine_du_parc else None, "confiance": recherche.machine.score}
    else:   # à Lyon, la description libre du technicien est gardée telle quelle (RES-2.2)
        machine = {"id": None, "libelle": lecture.machine_mention, "marque": None,
                   "confiance": meilleur_score(recherche.candidats_machines)}

    pieces = []
    for p in pieces_distinctes(recherche):
        if p.choix:
            pieces.append({"ref": p.choix.ref, "libelle": index.catalogue[p.choix.ref].libelle,
                           "quantite": p.lue.quantite, "confiance": p.choix.score})
        else:
            pieces.append({"ref": None, "libelle": p.lue.mention, "quantite": p.lue.quantite,
                           "confiance": meilleur_score(p.candidats)})

    contrat = recherche.contrat
    return Bon(id=bon_id, technicien=technicien.matricule, agence=technicien.agence, date=jour.isoformat(),
               texte=texte, client=client, machine=machine, pieces=pieces,
               duree_sur_site_min=lecture.duree_sur_site_min, resultat=lecture.resultat,
               contrat={"id": contrat.id if contrat else None, "formule": contrat.formule if contrat else None},
               citations=[c.model_dump() for c in lecture.citations])


def recalculer(con, index: Index, dossier: Dossier) -> dict:
    """Retrouve, assemble le bon, prépare les questions et refait toutes les décisions du dossier."""
    recherche = rechercher(con, index, dossier.lecture, dossier.texte, dossier.technicien, dossier.jour,
                           dossier.visite, dossier.client_impose, dossier.machine_imposee, dossier.pieces_imposees)
    bon = assembler_bon(dossier.id, dossier.technicien, dossier.jour, dossier.texte, dossier.lecture, recherche, index)
    machine_du_parc = index.machine(recherche.machine.ref) if recherche.machine else None
    machines = recherche.candidats_machines if recherche.client else []
    toutes = construire_questions(recherche.candidats_clients, machines,
                                  [(p.lue, p.candidats) for p in recherche.pieces], machine_du_parc, dossier.lecture)
    toutes = [q for q in toutes if q.id not in dossier.repondues]     # on ne repose pas une question
    resolution = vers_resolution(recherche, index, dossier.technicien, dossier.jour)   # ce que lisent les décisions
    decisions = traiter(bon, resolution, dossier.jour, trop_de_questions=len(toutes) > MAX_QUESTIONS,
                        con=con)
    dossier.bon, dossier.recherche, dossier.questions = bon, recherche, toutes
    registre.enregistrer(dossier, decisions)
    return {"bon": bon, "questions": questions_a_poser(toutes), "decisions": decisions}


def traiter_bon(con, index: Index, technicien_cle: str, texte: str, planif_id: str | None = None) -> dict:
    """POST /api/bons : comprendre, retrouver, questions, décisions."""
    technicien = donnees.technicien(con, technicien_cle)
    if technicien is None:
        raise Introuvable(f"Technicien inconnu : {technicien_cle}")
    visite, jour = None, reglages().dicte_aujourdhui
    if planif_id:
        visite = donnees.visite(con, planif_id)
        if visite is None:
            raise Introuvable(f"Visite planifiée inconnue : {planif_id}")
        jour = donnees.date_prevue(con, planif_id)
    dossier = Dossier(id=registre.nouvel_id(), technicien=technicien, jour=jour, texte=texte,
                      lecture=comprendre(texte), visite=visite)
    reponse = recalculer(con, index, dossier)
    registre.noter(technicien.matricule, "creer_bon", dossier.id, None,
                   {**_etat_bon(reponse["bon"]), "decisions": len(reponse["decisions"]),
                    "questions": [q.id for q in reponse["questions"]]})
    return reponse


def _ajouter_citation(lecture: Lecture, *citations: CitationLue) -> Lecture:
    return lecture.model_copy(update={"citations": [*lecture.citations, *citations]})


def repondre(con, index: Index, bon_id: str, question_id: str, valeur: str) -> dict:
    """POST /api/bons/{id}/reponses : la réponse du technicien complète le bon, puis tout est recalculé (CMP-2.3)."""
    dossier = registre.bons.get(bon_id)
    if dossier is None:
        raise Introuvable(f"Bon inconnu : {bon_id}")
    question = next((q for q in questions_a_poser(dossier.questions) if q.id == question_id), None)
    if question is None:
        raise Introuvable(f"Pas de question « {question_id} » en attente sur {bon_id}")
    reponse = lire_reponse(question, valeur)            # ValueError si ce n'est pas un des choix → 422

    if reponse.champ == "client":
        dossier.client_impose = (Candidat(reponse.ref, libelle_client(index, reponse.ref), 1.0, 1.0)
                                 if reponse.ref else None)
        dossier.machine_imposee = None                   # la machine se cherche chez le nouveau client
    elif reponse.champ == "machine" and reponse.ref:
        dossier.machine_imposee = Candidat(reponse.ref, libelle_machine(index.machine(reponse.ref)), 1.0, 1.0)
    elif reponse.champ.startswith("piece:") and reponse.ref:
        dossier.pieces_imposees[int(reponse.champ.split(":")[1])] = Candidat(
            reponse.ref, index.catalogue[reponse.ref].libelle, 1.0, 1.0)
    if reponse.champ == "plaque":
        dossier.lecture = dossier.lecture.model_copy(update={"charge_kg": reponse.charge_kg, "fluide": reponse.fluide})
        lues = [CitationLue(champ=c, extrait=valeur) for c, v in
                (("charge_kg", reponse.charge_kg), ("fluide", reponse.fluide)) if v is not None]
        dossier.lecture = _ajouter_citation(dossier.lecture, *lues)
    elif reponse.ref:
        dossier.lecture = _ajouter_citation(dossier.lecture, reponse.citation)
    dossier.repondues.add(question_id)
    avant = _etat_bon(dossier.bon)
    sortie = recalculer(con, index, dossier)
    registre.noter(dossier.technicien.matricule, "repondre", bon_id, avant, _etat_bon(sortie["bon"]),
                   {question_id: valeur})
    return sortie


# --- La file et les actions du bureau (VAL-2) -------------------------------------------------------

def file(statut: str | None = None, type_: str | None = None) -> list[dict]:
    """GET /api/file : décisions filtrées, montant décroissant (sans montant à la fin), chacune avec le bon
    entier dont elle vient (Bon de CONTRAT-API) : le bureau voit client, machine, pièces, durée et citations."""
    choisies = [d for d in registre.decisions.values()
                if (not statut or d.statut == statut) and (not type_ or d.type == type_)]
    choisies.sort(key=lambda d: (d.montant_cents is None, -(d.montant_cents or 0), d.id))
    return [{**d.model_dump(mode="json"), "bon": registre.bons[d.bon_id].bon.model_dump(mode="json")}
            for d in choisies]


CHAMPS_CORRIGEABLES = {"client", "machine", "pieces", "duree_sur_site_min"}


def _corriger(con, index: Index, dossier: Dossier, champs: dict) -> None:
    """Applique les corrections du bureau (client, machine, pièces, durée) ; ValueError si l'une est invalide."""
    if not champs or set(champs) - CHAMPS_CORRIGEABLES:
        raise ValueError(f"Champs corrigeables : {', '.join(sorted(CHAMPS_CORRIGEABLES))}")
    client_ref = dossier.client_impose.ref if dossier.client_impose else (
        dossier.bon.client.ref if dossier.bon else None)
    if "client" in champs:
        client_ref = champs["client"]
        if client_ref not in index.clients:
            raise ValueError(f"Client inconnu : {client_ref}")
        dossier.client_impose = Candidat(client_ref, libelle_client(index, client_ref), 1.0, 1.0)
        dossier.machine_imposee = None
    if "machine" in champs:
        machine = index.machine(champs["machine"])
        if machine is None:
            raise ValueError(f"Machine inconnue : {champs['machine']}")
        if client_ref and machine.client_ref != client_ref:
            raise ValueError(f"La machine {machine.equipement_id} appartient à {machine.client_ref}, pas à {client_ref}")
        if not client_ref:
            dossier.client_impose = Candidat(machine.client_ref, libelle_client(index, machine.client_ref), 1.0, 1.0)
        dossier.machine_imposee = Candidat(machine.equipement_id, libelle_machine(machine), 1.0, 1.0)
    for correction in champs.get("pieces", []):
        i, ref = correction.get("index"), correction.get("ref")
        if not isinstance(i, int) or not 0 <= i < len(dossier.lecture.pieces) or ref not in index.catalogue:
            raise ValueError(f"Correction de pièce invalide : {correction}")
        dossier.pieces_imposees[i] = Candidat(ref, index.catalogue[ref].libelle, 1.0, 1.0)
    if "duree_sur_site_min" in champs:
        duree = champs["duree_sur_site_min"]
        if not isinstance(duree, int) or not 0 <= duree <= 24 * 60:
            raise ValueError("La durée sur place se donne en minutes, entre 0 et 1 440")
        autres = [c for c in dossier.lecture.citations if c.champ != "duree_sur_site_min"]
        dossier.lecture = dossier.lecture.model_copy(update={
            "duree_sur_site_min": duree,
            "citations": [*autres, CitationLue(champ="duree_sur_site_min", extrait="corrigé au bureau")]})


def agir(con, index: Index, decision_id: str, action: str, champs: dict | None = None,
         motif: str | None = None) -> Decision:
    """POST /api/decisions/{id} : approuver, refuser (motif obligatoire) ou corriger (puis tout recalculer)."""
    decision = registre.decisions.get(decision_id)
    if decision is None:
        raise Introuvable(f"Décision inconnue : {decision_id}")
    if action == "approuver":
        # Une décision bloquée ne s'approuve pas (VAL-1.3) : seule une correction qui lève le blocage la recalcule.
        if decision.issue == "bloque":
            raise Interdit(f"Décision bloquée : {decision.motif}")
        apres = registre.remplacer(decision.model_copy(update={"statut": "approuvee"}))
        registre.noter("bureau", "approuver", decision_id, _etat_decision(decision), _etat_decision(apres))
        return apres
    if action == "refuser":
        if not motif or not motif.strip():
            raise ValueError("Un refus doit dire pourquoi (motif)")
        apres = registre.remplacer(decision.model_copy(
            update={"statut": "refusee", "motif": f"{decision.motif} — Refusée : {motif.strip()}"}))
        registre.noter("bureau", "refuser", decision_id, _etat_decision(decision), _etat_decision(apres), motif.strip())
        return apres
    if action == "corriger":
        dossier = registre.bons[decision.bon_id]
        avant = {"bon": _etat_bon(dossier.bon), "decision": _etat_decision(decision)}
        _corriger(con, index, dossier, champs or {})
        nouvelles = recalculer(con, index, dossier)["decisions"]
        meme_type = next((d for d in nouvelles if d.type == decision.type), None)
        if meme_type is None:
            apres = decision.model_copy(update={"statut": "corrigee",
                                                "motif": f"{decision.motif} — Ne s'applique plus après correction."})
        elif meme_type.issue == "bloque":
            apres = meme_type
        else:
            apres = registre.remplacer(meme_type.model_copy(update={"statut": "corrigee"}))
        registre.noter("bureau", "corriger", decision_id, avant,
                       {"bon": _etat_bon(dossier.bon), "decision": _etat_decision(apres)}, champs)
        return apres
    raise ValueError("Action inconnue : approuver, refuser ou corriger")


# --- Export CSV des factures (VAL-3) : en mémoire, rien n'est jamais écrit sur le disque ni dans data/ ---

# Aucun document ne donne le taux ; les données le prouvent : les 41 324 factures de factures_idf_sage.csv et
# factures_lyon_ebp.csv ont une TVA de 20 % du HT (au centime près).
TAUX_TVA_POURCENT = 20
AGENCES = {"gennevilliers": "Gennevilliers", "venissieux": "Vénissieux"}
COLONNES_SAGE = ["numero", "date_facture", "client_ref", "client_libelle", "nature", "intervention_id", "contrat_id",
                 "montant_ht", "tva", "montant_ttc"]
COLONNES_EBP = ["N° pièce", "Date", "Code client", "Client", "Nature", "Réf. bon", "Total HT", "TVA", "Total TTC"]
PREFIXES = {"Gennevilliers": "PROV-FA", "Vénissieux": "PROV-LY-F"}   # numéros provisoires, avant ceux du logiciel


def tva_cents(ht_cents: int) -> int:
    """TVA arrondie au centime le plus proche, en entiers (jamais de float)."""
    return (ht_cents * TAUX_TVA_POURCENT + 50) // 100


def euros_sage(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"                       # « 1140.00 »


def euros_ebp(cents: int) -> str:
    return f"{cents // 100:,}".replace(",", " ") + f",{cents % 100:02d}"   # « 1 140,00 »


def _factures_validees() -> list[tuple[Bon, Decision, str]]:
    """Factures approuvées ou automatiques, non nulles, avec leur numéro provisoire par agence."""
    retenues = [(registre.bons[d.bon_id].bon, d) for d in registre.decisions.values()
                if d.type == "facture" and d.statut in ("approuvee", "auto") and d.montant_cents]
    retenues.sort(key=lambda bd: (bd[0].date, bd[0].id, bd[1].id))
    compteurs: dict[str, int] = {}
    sortie = []
    for bon, d in retenues:
        compteurs[bon.agence] = compteurs.get(bon.agence, 0) + 1
        sortie.append((bon, d, f"{PREFIXES[bon.agence]}-{compteurs[bon.agence]:04d}"))
    return sortie


def export_factures(agence: str | None = None) -> tuple[bytes, str]:
    """CSV « proche de Sage » (Gennevilliers) ou « proche d'EBP » (Vénissieux) ; sans agence, tout au format Sage."""
    if agence:
        if normaliser_nom(agence) not in AGENCES:
            raise ValueError("Agence : Gennevilliers ou Vénissieux")
        agence = AGENCES[normaliser_nom(agence)]
    factures = [f for f in _factures_validees() if agence is None or f[0].agence == agence]
    tampon = io.StringIO()

    if agence == "Vénissieux":                                       # EBP : « ; », BOM, 1 140,00, jj/mm/aaaa
        ecrire = csv.writer(tampon, delimiter=";", lineterminator="\n")
        ecrire.writerow(COLONNES_EBP)
        for bon, d, numero in factures:
            ht, tva = d.montant_cents, tva_cents(d.montant_cents)
            ecrire.writerow([numero, date.fromisoformat(bon.date).strftime("%d/%m/%Y"), bon.client.ref, bon.client.nom,
                             "INTERVENTION", bon.id, euros_ebp(ht), euros_ebp(tva), euros_ebp(ht + tva)])
        return tampon.getvalue().encode("utf-8-sig"), "factures_venissieux_ebp.csv"

    ecrire = csv.writer(tampon, lineterminator="\n")                  # Sage : « , », 1140.00, aaaa-mm-jj
    ecrire.writerow(COLONNES_SAGE if agence else ["agence", *COLONNES_SAGE])
    for bon, d, numero in factures:
        ht, tva = d.montant_cents, tva_cents(d.montant_cents)
        ligne = [numero, bon.date, bon.client.ref, bon.client.nom, "intervention", bon.id, bon.contrat.id,
                 euros_sage(ht), euros_sage(tva), euros_sage(ht + tva)]
        ecrire.writerow(ligne if agence else [bon.agence, *ligne])
    nom = "factures_gennevilliers_sage.csv" if agence else "factures.csv"
    return tampon.getvalue().encode("utf-8"), nom
