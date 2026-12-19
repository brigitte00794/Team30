"""Décision 2 — Réclamer la garantie fabricant (spec 05).

Fonction pure sans accès base ni réseau (source : data/context-en/documents/garanties_fabricants.md).
Les mois calendrier sont calculés avec la bibliothèque standard (calendar) pour ne pas dépendre
de python-dateutil hors requirements.txt.
"""
import calendar
from collections.abc import Callable, Collection
from datetime import date

from backend.app.decisions.facture import formater_euros
from backend.app.modeles import (
    Bon,
    Clause,
    Decision,
    Ligne,
    MachineResolue,
    PieceResolue,
    Preuve,
    Resolution,
)

DOC_GARANTIES = "garanties_fabricants.md"

DUREE_MOIS: dict[str, int] = {
    "Polarys": 24,
    "Glacéo": 24,
    "Vulcane": 24,
    "Frigonord": 12,
    "Thermaline": 12,
    "Inoxa": 12,
    "Kalda": 12,
}

CONSOMMABLES: set[str] = {"FLUID", "FILTR", "JOINT", "SONDE", "THERM", "CONTA", "CONDO"}
FORFAIT_MO_CENTS = 6500

CANAL: dict[str, str] = {
    "Polarys": "portail (5 min)",
    "Inoxa": "portail distributeur (identifiants perdus)",
    "Glacéo": "PDF par courriel + photo de la plaque",
    "Kalda": "PDF par courriel",
    "Vulcane": "PDF par courriel + retour de la pièce",
    "Frigonord": "courriel au distributeur + numéro de série",
    "Thermaline": "courriel au distributeur + numéro de série",
}

CLAUSES_FABRICANT: dict[str, Clause] = {
    "Polarys": Clause(
        document=DOC_GARANTIES,
        texte="| Polarys | 24 months after commissioning | Online portal, 5 minutes per claim |",
    ),
    "Glacéo": Clause(
        document=DOC_GARANTIES,
        texte="| Glacéo | 24 months | PDF form by email + photo of the nameplate |",
    ),
    "Vulcane": Clause(
        document=DOC_GARANTIES,
        texte="| Vulcane | 24 months | PDF form by email + return of the defective part |",
    ),
    "Frigonord": Clause(
        document=DOC_GARANTIES,
        texte="| Frigonord | 12 months | Email to the distributor with serial number |",
    ),
    "Thermaline": Clause(
        document=DOC_GARANTIES,
        texte="| Thermaline | 12 months | Email to the distributor with serial number |",
    ),
    "Inoxa": Clause(
        document=DOC_GARANTIES,
        texte="| Inoxa | 12 months | Distributor portal (credentials with Martine, who left in 2024) |",
    ),
    "Kalda": Clause(
        document=DOC_GARANTIES,
        texte="| Kalda | 12 months | PDF form by email |",
    ),
}

CLAUSE_REMBOURSEMENT = Clause(
    document=DOC_GARANTIES,
    texte="The manufacturer reimburses via credit note the purchase price of the part and a flat labor allowance of €65 excl. VAT.",
)
CLAUSE_DELAI_60J = Clause(
    document=DOC_GARANTIES,
    texte="The claim must be submitted within 60 days of replacing the part. After that, automatic rejection.",
)
CLAUSE_EXCLUSIONS = Clause(
    document=DOC_GARANTIES,
    texte="Not covered: consumables (refrigerant, filters, gaskets, probes, universal thermostats, contactors, capacitors).",
)

ReclamationsExistantes = Collection[tuple[str, str]] | Callable[[str, str], bool]


def ajouter_mois(depart: date, mois: int) -> date:
    """Ajoute `mois` mois calendrier à `depart` en rabattant sur la fin de mois si nécessaire."""
    total_mois = (depart.month - 1) + mois
    annee = depart.year + total_mois // 12
    mois_cible = total_mois % 12 + 1
    dernier_jour = calendar.monthrange(annee, mois_cible)[1]
    return date(annee, mois_cible, min(depart.day, dernier_jour))


def est_consommable(piece: PieceResolue) -> bool:
    """Vérifie si une pièce fait partie des familles consommables ou des références -UNI- (GAR-1.2)."""
    ref = (piece.ref or "").strip().upper()
    if "-UNI-" in ref:
        return True
    famille = (piece.famille or "").strip().upper()
    if not famille and "-" in ref:
        famille = ref.split("-", 1)[0]
    return famille in CONSOMMABLES


def est_piece_eligible(piece: PieceResolue, machine: MachineResolue, date_bon: date) -> bool:
    """Vérifie l'éligibilité d'une pièce à la garantie constructeur à la date du bon (GAR-1.1, GAR-1.2)."""
    if not piece.ref or est_consommable(piece):
        return False
    marque_machine = (machine.marque or "").strip()
    marque_piece = (piece.marque or "").strip()
    if not marque_machine or marque_machine not in DUREE_MOIS or marque_piece != marque_machine:
        return False
    if machine.date_mise_en_service is None or machine.date_mise_en_service > date_bon:
        return False
    fin_garantie = ajouter_mois(machine.date_mise_en_service, DUREE_MOIS[marque_machine])
    return date_bon < fin_garantie


def _deja_reclamee(bon_id: str, ref_piece: str, existantes: ReclamationsExistantes) -> bool:
    if callable(existantes):
        return bool(existantes(bon_id, ref_piece))
    return (bon_id, ref_piece) in existantes


def decider_garantie(
    bon: Bon,
    res: Resolution,
    jour: date,
    reclamations_existantes: ReclamationsExistantes = (),
) -> list[Decision]:
    """Produit une décision de réclamation garantie par pièce éligible non encore réclamée."""
    date_bon = res.date or date.fromisoformat(bon.date)
    sorties: list[Decision] = []

    for idx, piece in enumerate(res.pieces, start=1):
        if not est_piece_eligible(piece, res.machine, date_bon):
            continue
        assert piece.ref is not None
        if _deja_reclamee(bon.id, piece.ref, reclamations_existantes):
            continue

        marque = (res.machine.marque or "").strip()
        clause_fab = CLAUSES_FABRICANT[marque]
        montant_piece = piece.prix_achat_cents * piece.quantite
        montant_total = montant_piece + FORFAIT_MO_CENTS

        lignes = [
            Ligne(
                libelle=f"Prix d'achat pièce {piece.libelle or piece.ref} ({piece.ref})",
                quantite=piece.quantite,
                pu_cents=piece.prix_achat_cents,
                total_cents=montant_piece,
                offert=False,
                clause=CLAUSE_REMBOURSEMENT,
            ),
            Ligne(
                libelle="Forfait main-d'œuvre garantie constructeur",
                quantite=1,
                pu_cents=FORFAIT_MO_CENTS,
                total_cents=FORFAIT_MO_CENTS,
                offert=False,
                clause=CLAUSE_REMBOURSEMENT,
            ),
        ]

        preuves = [
            Preuve(
                source="parc_equipements.csv",
                cle=res.machine.id or "machine",
                valeur=f"{marque} mise en service le {res.machine.date_mise_en_service}",
            ),
            Preuve(
                source="catalogue_pieces.csv",
                cle=piece.ref,
                valeur=f"Prix d'achat {formater_euros(piece.prix_achat_cents)}",
            ),
        ]

        sorties.append(
            Decision(
                id=f"DEC-GAR-{bon.id}-{idx}",
                bon_id=bon.id,
                type="garantie",
                issue="valide",
                titre=f"Réclamer garantie {marque} ({formater_euros(montant_total)})",
                montant_cents=montant_total,
                lignes=lignes,
                motif=f"Pièce {piece.ref} sous garantie {marque} ({DUREE_MOIS[marque]} mois) : réclamer {formater_euros(montant_total)}.",
                clauses=[clause_fab, CLAUSE_REMBOURSEMENT, CLAUSE_DELAI_60J],
                preuves=preuves,
                statut="auto",
            )
        )

    return sorties
