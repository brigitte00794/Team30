"""Tests TDD de la spec 04 — Décision 1 : facturer ou offrir."""
from fractions import Fraction

import pytest

from backend.app.decisions.facture import CLAUSES, COUVERTURE, TARIFS, heures_facturees


# --- Tâche 1.1 : TARIFS, COUVERTURE, heures_facturees, clauses exactes (P3, P4) --------------------


def test_p3_heures_facturees_demi_heure_entamee_minimum_une_heure():
    assert heures_facturees(0) == Fraction(1)
    assert heures_facturees(20) == Fraction(1)
    assert heures_facturees(60) == Fraction(1)
    assert heures_facturees(61) == Fraction(3, 2)
    assert heures_facturees(80) == Fraction(3, 2)
    assert heures_facturees(90) == Fraction(3, 2)
    assert heures_facturees(91) == Fraction(2)
    assert heures_facturees(120) == Fraction(2)
    assert heures_facturees(121) == Fraction(5, 2)


def test_p4_aucun_flottant_dans_tarifs_et_heures():
    for agence, grille in TARIFS.items():
        assert agence in ("Gennevilliers", "Vénissieux")
        for cle, montant in grille.items():
            assert isinstance(montant, int) and not isinstance(montant, bool), (agence, cle)
    assert TARIFS["Gennevilliers"] == {"deplacement": 7900, "heure": 9200, "etancheite": 14500}
    assert TARIFS["Vénissieux"] == {"deplacement": 6900, "heure": 8600, "etancheite": 13500}

    for minutes in (1, 20, 40, 60, 61, 80, 90, 91):
        h = heures_facturees(minutes)
        assert isinstance(h, Fraction)
        assert not isinstance(h, float)


def test_couverture_contrats_2026_et_clauses_sources():
    assert COUVERTURE[None] == {
        "deplacement": False,
        "main_oeuvre": False,
        "pieces": False,
        "etancheite": False,
    }
    assert COUVERTURE["Essentiel"] == {
        "deplacement": True,
        "main_oeuvre": False,
        "pieces": False,
        "etancheite": True,
    }
    assert COUVERTURE["Confort"] == {
        "deplacement": True,
        "main_oeuvre": True,
        "pieces": False,
        "etancheite": True,
    }
    assert COUVERTURE["Premium"] == {
        "deplacement": True,
        "main_oeuvre": True,
        "pieces": True,
        "etancheite": True,
    }
    assert CLAUSES["mo_grille"].document == "grille_tarifaire_2026.md"
    assert "Labor billed per half-hour started, one-hour minimum." in CLAUSES["mo_grille"].texte
    assert CLAUSES["six_semaines"].document == "conditions_contrats_2026.md"
    assert (
        "a report that has not been invoiced six weeks after the service call is never invoiced"
        in CLAUSES["six_semaines"].texte
    )
    with pytest.raises(ValueError):
        heures_facturees(-5)


# --- Tâche 1.2 : decider_facture par type, exemples recalculés à la main, P1 et P2 ------------------

from datetime import date
from backend.app.decisions.facture import decider_facture
from backend.app.modeles import (
    Bon,
    ClientBon,
    ClientResolu,
    ContratBon,
    ContratResolu,
    MachineBon,
    MachineResolue,
    PieceBon,
    PieceResolue,
    Resolution,
)


def _construire_cas(
    *,
    agence="Vénissieux",
    type_intervention="depannage",
    formule=None,
    duree_min=80,
    pieces_spec=None,
    date_bon=date(2026, 12, 1),
    confiance_client=0.95,
    confiance_machine=0.95,
    confiance_contrat=1.0,
):
    pieces_spec = pieces_spec or []
    contrat_id = "CT-2026-01" if formule else None
    bon = Bon(
        id="BON-TEST-04",
        technicien="E091",
        agence=agence,
        date=date_bon.isoformat(),
        texte="Intervention test facturation",
        client=ClientBon(ref="CLI-001", nom="Client Test", confiance=confiance_client),
        machine=MachineBon(id="EQ-001", libelle="Vitrine", marque="Glacéo", confiance=confiance_machine),
        pieces=[
            PieceBon(
                ref=p.get("ref", "POMPE-GLA-101"),
                libelle=p.get("libelle", "Pompe"),
                quantite=p.get("quantite", 1),
                confiance=p.get("confiance", 0.95),
            )
            for p in pieces_spec
        ],
        duree_sur_site_min=duree_min,
        resultat="resolu",
        contrat=ContratBon(id=contrat_id, formule=formule),
    )
    res = Resolution(
        agence=agence,
        type_intervention=type_intervention,
        date=date_bon,
        client=ClientResolu(ref="CLI-001", nom="Client Test", confiance=confiance_client),
        machine=MachineResolue(id="EQ-001", libelle="Vitrine", marque="Glacéo", confiance=confiance_machine),
        pieces=[
            PieceResolue(
                ref=p.get("ref", "POMPE-GLA-101"),
                libelle=p.get("libelle", "Pompe"),
                famille=p.get("famille", "POMPE"),
                marque=p.get("marque", "Glacéo"),
                prix_achat_cents=p.get("prix_achat_cents", 11000),
                prix_vente_cents=p["prix_vente_cents"],
                quantite=p.get("quantite", 1),
                confiance=p.get("confiance", 0.95),
            )
            for p in pieces_spec
        ],
        contrat=ContratResolu(id=contrat_id, formule=formule, confiance=confiance_contrat),
    )
    return bon, res


def test_exemples_recalcules_main_skill_regles_metier():
    jour = date(2026, 12, 1)

    # 1. Lyon, hors contrat, dépannage 80 min, pièce 214,30 € → 69 + 1,5×86 + 214,30 = 412,30 €
    bon, res = _construire_cas(
        agence="Vénissieux",
        type_intervention="depannage",
        formule=None,
        duree_min=80,
        pieces_spec=[{"libelle": "Pompe", "prix_vente_cents": 21430}],
    )
    dec = decider_facture(bon, res, jour)
    assert dec.type == "facture"
    assert dec.montant_cents == 41230
    assert [l.total_cents for l in dec.lignes] == [6900, 12900, 21430]
    assert [l.offert for l in dec.lignes] == [False, False, False]

    # 2. Même bon, client Confort → 0 + 0 + 214,30 = 214,30 €
    bon, res = _construire_cas(
        agence="Vénissieux",
        type_intervention="depannage",
        formule="Confort",
        duree_min=80,
        pieces_spec=[{"libelle": "Pompe", "prix_vente_cents": 21430}],
    )
    dec = decider_facture(bon, res, jour)
    assert dec.montant_cents == 21430
    assert [l.total_cents for l in dec.lignes] == [0, 0, 21430]
    assert [l.offert for l in dec.lignes] == [True, True, False]

    # 3. Même bon, client Premium → 0 + 0 + 0 = 0 € (trois lignes « offert » avec leur clause)
    bon, res = _construire_cas(
        agence="Vénissieux",
        type_intervention="depannage",
        formule="Premium",
        duree_min=80,
        pieces_spec=[{"libelle": "Pompe", "prix_vente_cents": 21430}],
    )
    dec = decider_facture(bon, res, jour)
    assert dec.montant_cents == 0
    assert len(dec.lignes) == 3
    assert all(l.offert and l.total_cents == 0 for l in dec.lignes)

    # 4. Paris, hors contrat, dépannage 20 min, sans pièce → 79 + 1×92 = 171,00 €
    bon, res = _construire_cas(
        agence="Gennevilliers",
        type_intervention="depannage",
        formule=None,
        duree_min=20,
        pieces_spec=[],
    )
    dec = decider_facture(bon, res, jour)
    assert dec.montant_cents == 17100
    assert [l.total_cents for l in dec.lignes] == [7900, 9200]

    # 5. Lyon, retour, hors contrat, 40 min → 0 + 1×86 = 86,00 €
    bon, res = _construire_cas(
        agence="Vénissieux",
        type_intervention="retour",
        formule=None,
        duree_min=40,
    )
    dec = decider_facture(bon, res, jour)
    assert dec.montant_cents == 8600
    assert dec.lignes[0].offert is True and dec.lignes[0].total_cents == 0
    assert dec.lignes[1].offert is False and dec.lignes[1].total_cents == 8600

    # 6. Lyon, retour, Essentiel, 40 min → 0 + 0 = 0 €
    bon, res = _construire_cas(
        agence="Vénissieux",
        type_intervention="revisite",
        formule="Essentiel",
        duree_min=40,
    )
    dec = decider_facture(bon, res, jour)
    assert dec.montant_cents == 0
    assert all(l.offert and l.total_cents == 0 for l in dec.lignes)

    # 7. Paris, contrôle d'étanchéité, hors contrat → 145,00 €
    bon, res = _construire_cas(
        agence="Gennevilliers",
        type_intervention="controle_etancheite",
        formule=None,
        duree_min=45,
    )
    dec = decider_facture(bon, res, jour)
    assert dec.montant_cents == 14500
    assert len(dec.lignes) == 1
    assert dec.lignes[0].total_cents == 14500 and not dec.lignes[0].offert


def test_p1_premium_toujours_zero_et_confort_pieces_seulement():
    jour = date(2026, 12, 1)
    pieces = [
        {"libelle": "Compresseur", "prix_vente_cents": 45000, "quantite": 1},
        {"libelle": "Filtre", "prix_vente_cents": 3250, "quantite": 2},
    ]
    for agence in ("Gennevilliers", "Vénissieux"):
        bon_p, res_p = _construire_cas(
            agence=agence,
            type_intervention="depannage",
            formule="Premium",
            duree_min=135,
            pieces_spec=pieces,
        )
        dec_p = decider_facture(bon_p, res_p, jour)
        assert dec_p.montant_cents == 0

        bon_c, res_c = _construire_cas(
            agence=agence,
            type_intervention="depannage",
            formule="Confort",
            duree_min=135,
            pieces_spec=pieces,
        )
        dec_c = decider_facture(bon_c, res_c, jour)
        assert dec_c.montant_cents == 45000 + 2 * 3250


def test_p2_retour_jamais_deplacement_facture_et_autres_types():
    jour = date(2026, 12, 1)
    for agence in ("Gennevilliers", "Vénissieux"):
        for formule in (None, "Essentiel", "Confort", "Premium"):
            bon, res = _construire_cas(
                agence=agence,
                type_intervention="revisite",
                formule=formule,
                duree_min=75,
                pieces_spec=[{"libelle": "Sonde", "prix_vente_cents": 4800}],
            )
            dec = decider_facture(bon, res, jour)
            ligne_dep = dec.lignes[0]
            assert "Déplacement" in ligne_dep.libelle
            assert ligne_dep.offert is True
            assert ligne_dep.total_cents == 0
            assert "return travel is never billed again" in ligne_dep.clause.texte

    # Étanchéité sous contrat → offerte (0 €) ; Lyon hors contrat → 135 €
    bon_ec, res_ec = _construire_cas(
        agence="Vénissieux", type_intervention="controle_etancheite", formule="Essentiel", duree_min=30
    )
    assert decider_facture(bon_ec, res_ec, jour).montant_cents == 0
    bon_eh, res_eh = _construire_cas(
        agence="Vénissieux", type_intervention="controle_etancheite", formule=None, duree_min=30
    )
    assert decider_facture(bon_eh, res_eh, jour).montant_cents == 13500

    # Préventive & visite de devis → 0 €
    for t in ("preventive", "visite_devis"):
        bon_g, res_g = _construire_cas(agence="Gennevilliers", type_intervention=t, formule=None, duree_min=30)
        dec_g = decider_facture(bon_g, res_g, jour)
        assert dec_g.montant_cents == 0
        assert all(l.offert and l.total_cents == 0 for l in dec_g.lignes)

    # Client absent : hors contrat → déplacement seul ; sous contrat → 0 €
    bon_abs_hc, res_abs_hc = _construire_cas(
        agence="Gennevilliers", type_intervention="client_absent", formule=None, duree_min=None
    )
    assert decider_facture(bon_abs_hc, res_abs_hc, jour).montant_cents == 7900

    bon_abs_ct, res_abs_ct = _construire_cas(
        agence="Gennevilliers", type_intervention="client_absent", formule="Essentiel", duree_min=None
    )
    assert decider_facture(bon_abs_ct, res_abs_ct, jour).montant_cents == 0
