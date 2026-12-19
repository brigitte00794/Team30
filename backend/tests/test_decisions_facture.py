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


# --- Tâche 2.1 : Issues valide / a_valider / bloque (> 6 semaines) et litige évité ------------------


def test_fac_2_1_et_2_2_issues_confiance_duree_et_plafond_1500_euros():
    jour = date(2026, 12, 1)

    # Cas nominal tout ≥ 0,85, durée connue, total < 1 500 € → valide / auto
    bon_ok, res_ok = _construire_cas(duree_min=60, pieces_spec=[{"prix_vente_cents": 20000}])
    dec_ok = decider_facture(bon_ok, res_ok, jour)
    assert dec_ok.issue == "valide"
    assert dec_ok.statut == "auto"

    # Confiance client < 0,85 → a_valider avec mention du client
    bon_cli, res_cli = _construire_cas(confiance_client=0.72)
    dec_cli = decider_facture(bon_cli, res_cli, jour)
    assert dec_cli.issue == "a_valider"
    assert dec_cli.statut == "en_attente"
    assert "client" in dec_cli.motif.lower()

    # Confiance machine < 0,85 → a_valider avec mention de la machine
    bon_mac, res_mac = _construire_cas(confiance_machine=0.60)
    dec_mac = decider_facture(bon_mac, res_mac, jour)
    assert dec_mac.issue == "a_valider"
    assert "machine" in dec_mac.motif.lower()

    # Confiance contrat < 0,85 (ex. repli contrat client sur bon papier lyonnais) → a_valider
    bon_ct, res_ct = _construire_cas(formule="Confort", confiance_contrat=0.70)
    dec_ct = decider_facture(bon_ct, res_ct, jour)
    assert dec_ct.issue == "a_valider"
    assert "contrat" in dec_ct.motif.lower()

    # Confiance pièce < 0,85 → a_valider avec mention de la pièce
    bon_p, res_p = _construire_cas(pieces_spec=[{"prix_vente_cents": 12000, "confiance": 0.70}])
    dec_p = decider_facture(bon_p, res_p, jour)
    assert dec_p.issue == "a_valider"
    assert "pièce" in dec_p.motif.lower()

    # Durée sur site inconnue → a_valider avec mention de la durée
    bon_dur, res_dur = _construire_cas(duree_min=None)
    dec_dur = decider_facture(bon_dur, res_dur, jour)
    assert dec_dur.issue == "a_valider"
    assert "durée" in dec_dur.motif.lower()

    # Total ≥ 1 500,00 € HT (150 000 centimes) → a_valider
    bon_cher, res_cher = _construire_cas(duree_min=60, pieces_spec=[{"prix_vente_cents": 140000}])
    dec_cher = decider_facture(bon_cher, res_cher, jour)
    assert dec_cher.montant_cents == 6900 + 8600 + 140000  # 155 500 >= 150 000
    assert dec_cher.issue == "a_valider"
    assert "1 500" in dec_cher.motif or "1500" in dec_cher.motif


def test_fac_2_3_bloque_au_dela_de_six_semaines_avec_clause():
    jour = date(2026, 12, 1)

    # Exactement 42 jours (6 semaines) → encore facturable (valide)
    bon_42, res_42 = _construire_cas(date_bon=date(2026, 10, 20), duree_min=45)
    dec_42 = decider_facture(bon_42, res_42, jour)
    assert dec_42.issue == "valide"

    # 43 jours (> 6 semaines) → bloque, même si une confiance manque (bloque > a_valider)
    bon_43, res_43 = _construire_cas(date_bon=date(2026, 10, 19), duree_min=45, confiance_machine=0.5)
    dec_43 = decider_facture(bon_43, res_43, jour)
    assert dec_43.issue == "bloque"
    assert dec_43.statut == "en_attente"
    assert any(
        c.document == "conditions_contrats_2026.md"
        and "a report that has not been invoiced six weeks after the service call is never invoiced" in c.texte
        for c in dec_43.clauses
    )


def test_fac_2_4_signalement_litige_evite_confort_et_premium():
    jour = date(2026, 12, 1)

    # Client Premium : déplacement (69 €) + MO 1,5 h (129 €) + pièce (214,30 €) = 412,30 € évités
    bon_prem, res_prem = _construire_cas(
        agence="Vénissieux",
        formule="Premium",
        duree_min=80,
        pieces_spec=[{"libelle": "Pompe", "prix_vente_cents": 21430}],
    )
    dec_prem = decider_facture(bon_prem, res_prem, jour)
    assert dec_prem.montant_cents == 0
    assert "litige évité" in dec_prem.motif.lower()
    preuve_prem = next((p for p in dec_prem.preuves if p.cle == "litige_evite_cents"), None)
    assert preuve_prem is not None and preuve_prem.valeur == "41230"

    # Client Confort : déplacement (69 €) + MO 1,5 h (129 €) = 198,00 € évités (pièce facturée)
    bon_conf, res_conf = _construire_cas(
        agence="Vénissieux",
        formule="Confort",
        duree_min=80,
        pieces_spec=[{"libelle": "Pompe", "prix_vente_cents": 21430}],
    )
    dec_conf = decider_facture(bon_conf, res_conf, jour)
    assert dec_conf.montant_cents == 21430
    assert "litige évité" in dec_conf.motif.lower()
    preuve_conf = next((p for p in dec_conf.preuves if p.cle == "litige_evite_cents"), None)
    assert preuve_conf is not None and preuve_conf.valeur == "19800"
