"""Tests TDD de la spec 06 — Décision 3 : pièce et retour (avec fonction de stock injectée)."""
from datetime import date

from backend.app.decisions.piece import EtatStockPiece, chercher_action_piece, decider_piece
from backend.app.modeles import (
    Bon,
    ClientResolu,
    MachineResolue,
    PieceResolue,
    Resolution,
)


def _cas_piece(
    *,
    agence="Vénissieux",
    resultat="piece_a_commander",
    texte="Panne pompe de relevage, il me manquait la pièce dans le camion.",
    ref_piece="POMPE-GLA-101",
    priorite="P1",
):
    bon = Bon(
        id="BON-PIE-01",
        technicien="E091",
        agence=agence,
        date="2026-12-01",
        texte=texte,
        duree_sur_site_min=45,
        resultat=resultat,
    )
    res = Resolution(
        agence=agence,
        type_intervention="depannage",
        date=date(2026, 12, 1),
        priorite=priorite,
        client=ClientResolu(ref="411LY0042", nom="Le Comptoir Lyonnais", confiance=0.95),
        machine=MachineResolue(
            id="EQ-241156",
            libelle="Vitrine Glacéo",
            marque="Glacéo",
            confiance=0.95,
        ),
        pieces=[
            PieceResolue(
                ref=ref_piece,
                libelle="Pompe Glacéo",
                famille="POMPE",
                marque="Glacéo",
                prix_achat_cents=11200,
                prix_vente_cents=21430,
                quantite=1,
                confiance=0.95,
            )
        ],
    )
    return bon, res


# --- Tâche 1.1 : Recherche camion → magasin agence → autre magasin ; action ; kit 2019 ---------------


def test_p1_piece_dans_camion_pas_de_retour():
    jour = date(2026, 12, 1)
    bon, res = _cas_piece(agence="Vénissieux")

    def stock_camion(tech: str, ref: str) -> EtatStockPiece:
        assert tech == "E091" and ref == "POMPE-GLA-101"
        return EtatStockPiece(camion=2, quantite_cible_kit=1)

    dec = decider_piece(bon, res, jour, chercher_stock=stock_camion)
    assert dec is not None
    assert dec.type == "piece_retour"
    assert "dans ton camion" in dec.motif.lower()
    assert dec.issue == "valide"
    # P1 : pas de retour à planifier quand la pièce est dans le camion
    assert dec.brouillon is None
    assert not any(p.cle == "retour_a_planifier" for p in dec.preuves)


def test_ordre_recherche_magasin_agence_puis_autre_magasin():
    # Technicien de Vénissieux : d'abord magasin de Vénissieux (> seuil_reappro), sinon Gennevilliers
    etat_lyon = EtatStockPiece(
        camion=0, stock_venissieux=4, stock_gennevilliers=10, seuil_reappro=2
    )
    action_lyon, en_stock_lyon = chercher_action_piece("Vénissieux", 1, etat_lyon)
    assert action_lyon == "à prendre au magasin de Vénissieux"
    assert en_stock_lyon is True

    # Vénissieux sous ou égal au seuil de réappro (2 <= 2), mais Gennevilliers disponible (5 > 2)
    etat_idf = EtatStockPiece(
        camion=0, stock_venissieux=2, stock_gennevilliers=5, seuil_reappro=2
    )
    action_idf, en_stock_idf = chercher_action_piece("Vénissieux", 1, etat_idf)
    assert action_idf == "à prendre au magasin de Gennevilliers"
    assert en_stock_idf is True


def test_p2_piece_absente_ou_sous_seuil_a_commander_et_suggestion_kit():
    jour = date(2026, 12, 1)
    bon, res = _cas_piece(agence="Gennevilliers")

    # Stock <= seuil partout + hors kit 2019 (cible=0) mais utilisée 4 fois sur 12 mois → à commander + kit
    def stock_vide_mais_frequente(_tech: str, _ref: str) -> dict[str, int]:
        return {
            "camion": 0,
            "quantite_cible_kit": 0,
            "stock_gennevilliers": 1,
            "stock_venissieux": 0,
            "seuil_reappro": 1,
            "utilisations_12m": 4,
        }

    dec = decider_piece(bon, res, jour, chercher_stock=stock_vide_mais_frequente)
    assert dec is not None
    assert "à commander" in dec.motif.lower()
    assert dec.issue == "a_valider"
    # PIE-1.3 : suggestion d'ajout au kit véhicule 2019
    assert "kit" in dec.motif.lower()
    assert any(p.cle == "suggestion_kit" for p in dec.preuves)
    assert any(c.document == "kit_vehicule_2019.md" for c in dec.clauses)

    # Bon résolu sans pièce manquante → pas de décision pièce/retour
    bon_resolu, res_resolu = _cas_piece(
        resultat="resolu", texte="Remplacement effectué, tout fonctionne."
    )
    assert decider_piece(bon_resolu, res_resolu, jour, chercher_stock=stock_vide_mais_frequente) is None


# --- Tâche 2.1 : Retour à planifier, clause du déplacement gratuit, issues ---------------------------

import json


def test_pie_2_1_a_2_3_retour_planifie_clause_deplacement_et_issues():
    jour = date(2026, 12, 1)

    # Cas 1 : pièce disponible au magasin de Vénissieux → en stock (valide) + retour à planifier + déplacement 0 €
    bon_mag, res_mag = _cas_piece(agence="Vénissieux", priorite="P1")
    dec_mag = decider_piece(
        bon_mag,
        res_mag,
        jour,
        chercher_stock=lambda _t, _r: EtatStockPiece(
            camion=0, stock_venissieux=5, stock_gennevilliers=2, seuil_reappro=1
        ),
    )
    assert dec_mag is not None
    assert dec_mag.issue == "valide"
    assert dec_mag.statut == "auto"
    assert dec_mag.brouillon is not None
    assert "Retour à planifier chez Le Comptoir Lyonnais" in dec_mag.brouillon
    assert "P1" in dec_mag.brouillon
    assert "déplacement" in dec_mag.brouillon.lower()

    # Vérifie l'objet retour au format des visites planifiées
    preuve_retour = next((p for p in dec_mag.preuves if p.cle == "retour_a_planifier"), None)
    assert preuve_retour is not None
    retour = json.loads(preuve_retour.valeur)
    assert retour["client_ref"] == "411LY0042"
    assert retour["equipement_id"] == "EQ-241156"
    assert retour["piece_attendue"] == "POMPE-GLA-101"
    assert retour["priorite"] == "P1"
    assert retour["origine"] == "BON-PIE-01"
    assert retour["type"] == "revisite"
    assert retour["statut"] == "planifiee"

    # Ligne déplacement retour non refacturé avec clause exacte
    assert len(dec_mag.lignes) == 1
    assert dec_mag.lignes[0].offert is True
    assert dec_mag.lignes[0].total_cents == 0
    assert dec_mag.lignes[0].pu_cents == 6900
    assert "return travel is never billed again" in dec_mag.lignes[0].clause.texte

    # Cas 2 : pièce à commander → issue a_valider + statut retour en_attente_piece + « dès réception »
    bon_cmd, res_cmd = _cas_piece(agence="Gennevilliers", priorite="P2")
    dec_cmd = decider_piece(
        bon_cmd,
        res_cmd,
        jour,
        chercher_stock=lambda _t, _r: EtatStockPiece(
            camion=0, stock_gennevilliers=0, stock_venissieux=0, seuil_reappro=1
        ),
    )
    assert dec_cmd is not None
    assert dec_cmd.issue == "a_valider"
    assert dec_cmd.statut == "en_attente"
    assert dec_cmd.brouillon is not None and "dès réception de POMPE-GLA-101" in dec_cmd.brouillon
    preuve_cmd = next(p for p in dec_cmd.preuves if p.cle == "retour_a_planifier")
    retour_cmd = json.loads(preuve_cmd.valeur)
    assert retour_cmd["statut"] == "en_attente_piece"
    assert retour_cmd["priorite"] == "P2"
    assert any("return travel is never billed again" in c.texte for c in dec_cmd.clauses)
