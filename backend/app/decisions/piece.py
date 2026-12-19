"""Décision 3 — Trouver la pièce et préparer le retour (spec 06).

Fonction pure : la consultation des stocks camion / magasins et l'historique d'utilisation
sur 12 mois sont fournis par la fonction injectée `chercher_stock`.
"""
from collections.abc import Callable
from datetime import date

from pydantic import BaseModel

from backend.app.decisions.facture import CLAUSES as CLAUSES_FACTURE, SEUIL_CONFIANCE
from backend.app.modeles import (
    Agence,
    Bon,
    Clause,
    Decision,
    Issue,
    Preuve,
    Resolution,
    StatutDecision,
)

DOC_KIT = "kit_vehicule_2019.md"
DOC_PROCEDURE = "procedure_depannage_2019.md"

CLAUSE_KIT_2019 = Clause(
    document=DOC_KIT,
    texte=(
        "Defined in March 2019 by the former technical manager. Each vehicle must contain these part numbers, "
        "at the target quantity listed in the vehicle inventory. Never revised since."
    ),
)

MOTS_PIECE_MANQUANTE = (
    "manquait",
    "manquante",
    "manque",
    "pas dans le camion",
    "plus en stock",
    "à commander",
    "a commander",
)


class EtatStockPiece(BaseModel):
    camion: int = 0
    quantite_cible_kit: int = 0
    stock_gennevilliers: int = 0
    stock_venissieux: int = 0
    seuil_reappro: int = 0
    utilisations_12m: int = 0


ChercherStock = Callable[[str, str], EtatStockPiece | dict[str, int] | None]


def _est_piece_manquante(bon: Bon) -> bool:
    if bon.resultat == "piece_a_commander":
        return True
    texte = (bon.texte or "").lower()
    return any(mot in texte for mot in MOTS_PIECE_MANQUANTE)


def chercher_action_piece(
    agence: Agence,
    quantite_requise: int,
    etat: EtatStockPiece,
) -> tuple[str, bool]:
    """Cherche la pièce dans l'ordre : camion → magasin de l'agence → autre magasin (PIE-1.1, PIE-1.2).

    Renvoie `(action, en_stock)`. Un magasin est considéré disponible si son stock dépasse
    strictement `seuil_reappro` et couvre `quantite_requise`.
    """
    qte = max(1, quantite_requise)
    if etat.camion >= qte:
        return "dans ton camion", True

    if agence == "Gennevilliers":
        stock_local, nom_local = etat.stock_gennevilliers, "Gennevilliers"
        stock_autre, nom_autre = etat.stock_venissieux, "Vénissieux"
    else:
        stock_local, nom_local = etat.stock_venissieux, "Vénissieux"
        stock_autre, nom_autre = etat.stock_gennevilliers, "Gennevilliers"

    if stock_local > etat.seuil_reappro and stock_local >= qte:
        return f"à prendre au magasin de {nom_local}", True
    if stock_autre > etat.seuil_reappro and stock_autre >= qte:
        return f"à prendre au magasin de {nom_autre}", True

    return "à commander", False


def _lire_stock(chercher_stock: ChercherStock | None, technicien: str, ref_piece: str) -> EtatStockPiece:
    if chercher_stock is None:
        return EtatStockPiece()
    brut = chercher_stock(technicien, ref_piece)
    if brut is None:
        return EtatStockPiece()
    if isinstance(brut, EtatStockPiece):
        return brut
    return EtatStockPiece.model_validate(brut)


def decider_piece(
    bon: Bon,
    res: Resolution,
    jour: date,
    chercher_stock: ChercherStock | None = None,
) -> Decision | None:
    """Propose l'action d'approvisionnement pièce et suggère une mise à jour du kit 2019 (PIE-1)."""
    del jour  # signature uniforme (bon, res, jour, ...)
    if not _est_piece_manquante(bon):
        return None

    agence: Agence = res.agence or bon.agence
    piece = res.pieces[0] if res.pieces else None
    ref_piece = piece.ref if piece and piece.ref else None
    libelle_piece = (piece.libelle if piece else "") or ref_piece or "pièce à identifier"
    qte_requise = piece.quantite if piece else 1

    if ref_piece is None:
        action, en_stock = "à commander", False
        etat = EtatStockPiece()
    else:
        etat = _lire_stock(chercher_stock, bon.technicien, ref_piece)
        action, en_stock = chercher_action_piece(agence, qte_requise, etat)

    clauses: list[Clause] = []
    preuves: list[Preuve] = [
        Preuve(
            source="stock_vehicules.csv / stock_magasins.csv",
            cle=ref_piece or "inconnue",
            valeur=(
                f"camion={etat.camion}, Gennevilliers={etat.stock_gennevilliers}, "
                f"Vénissieux={etat.stock_venissieux}, seuil={etat.seuil_reappro}"
            ),
        )
    ]

    note_kit = ""
    if ref_piece and etat.quantite_cible_kit == 0 and etat.utilisations_12m >= 3:
        clauses.append(CLAUSE_KIT_2019)
        preuves.append(
            Preuve(
                source="stock_vehicules.csv",
                cle="suggestion_kit",
                valeur=(
                    f"Ajouter {ref_piece} au kit camion de {bon.technicien} "
                    f"({etat.utilisations_12m} utilisations sur 12 mois, cible actuelle 0)"
                ),
            )
        )
        note_kit = (
            f" Suggestion kit camion : {ref_piece} hors kit 2019 mais posée "
            f"{etat.utilisations_12m} fois sur 12 mois."
        )

    if action != "dans ton camion":
        clauses.append(CLAUSES_FACTURE["retour_deplacement"])

    conf_ok = (
        ref_piece is not None
        and res.client.confiance >= SEUIL_CONFIANCE
        and res.machine.confiance >= SEUIL_CONFIANCE
        and (piece is not None and piece.confiance >= SEUIL_CONFIANCE)
    )
    issue: Issue = "valide" if (en_stock and conf_ok) else "a_valider"
    statut: StatutDecision = "auto" if issue == "valide" else "en_attente"
    titre = f"Pièce {ref_piece or libelle_piece} : {action}"
    motif = f"Pièce {libelle_piece} ({ref_piece or 'réf. à confirmer'}) : {action}.{note_kit}"

    return Decision(
        id=f"DEC-PIE-{bon.id}",
        bon_id=bon.id,
        type="piece_retour",
        issue=issue,
        titre=titre,
        montant_cents=0,
        lignes=[],
        motif=motif,
        clauses=clauses,
        preuves=preuves,
        brouillon=None,
        statut=statut,
    )
