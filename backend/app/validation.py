"""Orchestration d'un bon (spec 10) : comprendre → retrouver → décider → questions, puis la file « à valider ».

L'agent traite seul les cas clairs (issue « valide » → statut « auto ») ; tout le reste attend un humain.
Les décisions elles-mêmes (montants, garanties…) sont calculées par backend/app/decisions/ (specs 04 à 09),
jamais par le modèle.
"""
import importlib
import logging
import threading
from dataclasses import dataclass, field
from datetime import date

from . import donnees
from .comprendre import (MAX_QUESTIONS, Bon, Lecture, Question, comprendre, construire_questions, questions_a_poser)
from .config import reglages
from .contrat_api import Decision
from .retrouver import Index, Recherche, rechercher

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


def traiter(bon: Bon, recherche: Recherche | None, jour: date, trop_de_questions: bool = False) -> list[Decision]:
    """Appelle toutes les décisions du bon et fixe leur statut (VAL-1.1, VAL-1.2, VAL-1.4, CMP-2.4)."""
    sorties = []
    for type_, decider in DECISIONS:
        try:
            resultat = decider(bon, recherche, jour)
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
        maj["statut"] = "auto" if maj.get("issue", decision.issue) == "valide" else "en_attente"
        finales.append(decision.model_copy(update=maj))
    return finales


# --- Registre en mémoire (une démo n'a pas besoin de persistance longue) ---------------------------

@dataclass
class Dossier:
    """Tout ce qu'on sait d'un bon : de quoi répondre aux questions et recalculer après une correction."""
    bon: Bon
    lecture: Lecture
    recherche: Recherche
    questions: list[Question]          # toutes les questions utiles (seules les 2 premières sont posées)
    decisions: list[str] = field(default_factory=list)


class Registre:
    def __init__(self) -> None:
        self.bons: dict[str, Dossier] = {}
        self.decisions: dict[str, Decision] = {}
        self._compteur = 0
        self._verrou = threading.Lock()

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
            self.bons[dossier.bon.id] = dossier


registre = Registre()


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
    for p in recherche.pieces:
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
               citations=lecture.citations)


def traiter_bon(con, index: Index, technicien_cle: str, texte: str, planif_id: str | None = None) -> dict:
    """POST /api/bons : comprendre, retrouver, questions, décisions. Lève LookupError si technicien ou visite inconnus."""
    technicien = donnees.technicien(con, technicien_cle)
    if technicien is None:
        raise LookupError(f"Technicien inconnu : {technicien_cle}")
    visite, jour = None, reglages().dicte_aujourdhui
    if planif_id:
        visite = donnees.visite(con, planif_id)
        if visite is None:
            raise LookupError(f"Visite planifiée inconnue : {planif_id}")
        jour = donnees.date_prevue(con, planif_id)

    lecture = comprendre(texte)
    recherche = rechercher(con, index, lecture, texte, technicien, jour, visite)
    bon = assembler_bon(registre.nouvel_id(), technicien, jour, texte, lecture, recherche, index)

    machine_du_parc = index.machine(recherche.machine.ref) if recherche.machine else None
    machines = recherche.candidats_machines if recherche.client else []
    toutes = construire_questions(recherche.candidats_clients, machines,
                                  [(p.lue, p.candidats) for p in recherche.pieces], machine_du_parc, lecture)
    decisions = traiter(bon, recherche, jour, trop_de_questions=len(toutes) > MAX_QUESTIONS)

    registre.enregistrer(Dossier(bon, lecture, recherche, toutes), decisions)
    return {"bon": bon, "questions": questions_a_poser(toutes), "decisions": decisions}
