"""Décision 3 — Trouver la pièce et préparer le retour (spec 06).

Fonction pure : la consultation des stocks camion / magasins et l'historique d'utilisation
sur 12 mois sont fournis par la fonction injectée `chercher_stock`.
"""
from collections.abc import Callable
from datetime import date
import json

from pydantic import BaseModel

from backend.app.decisions.facture import (
    CLAUSES as CLAUSES_FACTURE,
    SEUIL_CONFIANCE,
    TARIFS,
)
from backend.app.modeles import (
    Agence,
    Bon,
    Clause,
    Decision,
    Issue,
    Ligne,
    Preuve,
    Resolution,
    StatutDecision,
)

DOC_KIT = "kit_vehicule_2019.md"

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


def construire_retour_planifie(
    bon: Bon,
    res: Resolution,
    ref_piece: str | None,
    en_stock: bool,
) -> dict[str, str | None]:
    """Construit l'objet de retour au format des visites planifiées (PIE-2.1)."""
    agence: Agence = res.agence or bon.agence
    return {
        "agence": agence,
        "client_ref": res.client.ref,
        "client_nom": res.client.nom,
        "equipement_id": res.machine.id,
        "type": "revisite",
        "priorite": res.priorite or "P2",
        "technicien": bon.technicien,
        "statut": "planifiee" if en_stock else "en_attente_piece",
        "piece_attendue": ref_piece,
        "origine": bon.id,
        "intervention_origine": bon.id,
    }


def decider_piece(
    bon: Bon,
    res: Resolution,
    jour: date,
    chercher_stock: ChercherStock | None = None,
) -> Decision | None:
    """Propose l'action pièce, prépare le retour éventuel et rappelle le déplacement gratuit (PIE-1, PIE-2)."""
    del jour
    if not _est_piece_manquante(bon):
        return None

    agence: Agence = res.agence or bon.agence
    # La pièce qui manque (« il me manquait le joint ») ; sinon la première citée.
    piece = next((p for p in res.pieces if p.manquante), res.pieces[0] if res.pieces else None)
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

    lignes: list[Ligne] = []
    brouillon: str | None = None

    if action != "dans ton camion":
        clause_retour = CLAUSES_FACTURE["retour_deplacement"]
        clauses.append(clause_retour)
        lignes.append(
            Ligne(
                libelle=f"Déplacement retour ({agence}) — non refacturé",
                quantite=1,
                pu_cents=TARIFS[agence]["deplacement"],
                total_cents=0,
                offert=True,
                clause=clause_retour,
            )
        )
        retour = construire_retour_planifie(bon, res, ref_piece, en_stock)
        preuves.append(
            Preuve(
                source="interventions_planifiees.csv",
                cle="retour_a_planifier",
                valeur=json.dumps(retour, ensure_ascii=False),
            )
        )
        nom_client = res.client.nom or res.client.ref or "le client"
        nom_machine = res.machine.libelle or res.machine.id or "l'équipement"
        cible_piece = ref_piece or libelle_piece
        if en_stock:
            brouillon = (
                f"Retour à planifier chez {nom_client} sur {nom_machine} (priorité {res.priorite}) : "
                f"pièce {cible_piece} {action}. Le déplacement du retour ne sera pas refacturé."
            )
        else:
            brouillon = (
                f"Retour à planifier chez {nom_client} sur {nom_machine} dès réception de {cible_piece} "
                f"(priorité {res.priorite}). Le déplacement du retour ne sera pas refacturé."
            )

    conf_ok = (
        ref_piece is not None
        and res.client.confiance >= SEUIL_CONFIANCE
        and res.machine.confiance >= SEUIL_CONFIANCE
        and (piece is not None and piece.confiance >= SEUIL_CONFIANCE)
    )
    issue: Issue = "valide" if (en_stock and conf_ok) else "a_valider"
    statut: StatutDecision = "auto" if issue == "valide" else "en_attente"
    titre = f"Pièce {ref_piece or libelle_piece} : {action}"
    note_retour = (
        " Retour à planifier (déplacement non refacturé)." if action != "dans ton camion" else ""
    )
    motif = f"Pièce {libelle_piece} ({ref_piece or 'réf. à confirmer'}) : {action}.{note_retour}{note_kit}"

    return Decision(
        id=f"DEC-PIE-{bon.id}",
        bon_id=bon.id,
        type="piece_retour",
        issue=issue,
        titre=titre,
        montant_cents=0,
        lignes=lignes,
        motif=motif,
        clauses=clauses,
        preuves=preuves,
        brouillon=brouillon,
        statut=statut,
    )
