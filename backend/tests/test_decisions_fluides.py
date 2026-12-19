"""Tests TDD de la spec 07 — Décision 4 : contrôle d'étanchéité réglementaire (tâche 1.1)."""
from datetime import date
from decimal import Decimal

from backend.app.decisions.fluides import PRG, decider_fluides, periode_mois, teq_co2
from backend.app.modeles import (
    Bon,
    ClientResolu,
    ContratResolu,
    MachineResolue,
    Resolution,
)


def _cas_fluides(
    *,
    agence="Vénissieux",
    fluide="R404A",
    charge_kg="12,34",
    dernier_controle=date(2025, 10, 1),
    formule=None,
    type_intervention="depannage",
):
    bon = Bon(
        id="BON-FLU-01",
        technicien="E091",
        agence=agence,
        date="2026-12-01",
        texte="Dépannage chambre froide négative.",
        duree_sur_site_min=60,
        resultat="resolu",
    )
    res = Resolution(
        agence=agence,
        type_intervention=type_intervention,
        date=date(2026, 12, 1),
        client=ClientResolu(ref="411LY0042", nom="Boucherie des Halles", confiance=0.95),
        machine=MachineResolue(
            id="EQ-300100",
            libelle="Chambre froide négative",
            marque="Polarys",
            fluide=fluide,
            charge_kg=charge_kg,  # type: ignore[arg-type]
            dernier_controle=dernier_controle,
            confiance=0.95,
        ),
        contrat=ContratResolu(
            id="CT-2026-99" if formule else None,
            formule=formule,
            confiance=1.0,
        ),
    )
    return bon, res


def test_p1_calcul_teq_co2_et_seuils_12_mois_et_6_mois():
    assert PRG == {
        "R404A": 3922,
        "R134a": 1430,
        "R452A": 2140,
        "R449A": 1397,
        "R290": 3,
        "R744": 1,
    }
    # 12,34 kg de R404A = 48,39748 t (~48,4 t) → entre 5 et 50 t → tous les 12 mois
    teq_12 = teq_co2("12,34", "R404A")
    assert teq_12 == Decimal("48.39748")
    assert round(teq_12, 1) == Decimal("48.4")
    assert periode_mois(teq_12) == 12

    # 13 kg de R404A = 50,986 t (~51,0 t) → ≥ 50 t → tous les 6 mois
    teq_13 = teq_co2(Decimal("13"), "R404A")
    assert teq_13 == Decimal("50.986")
    assert round(teq_13, 1) == Decimal("51.0")
    assert periode_mois(teq_13) == 6

    # 3,5 kg de R134a = 5,005 t → ≥ 5 t → 12 mois ; 3,4 kg = 4,862 t → non soumis (None)
    assert periode_mois(teq_co2(Decimal("3.5"), "R134a")) == 12
    assert periode_mois(teq_co2(Decimal("3.4"), "R134a")) is None


def test_p2_r290_propane_jamais_soumis():
    jour = date(2026, 12, 1)
    for charge in ("0,15", "5", "150", "2500"):
        bon, res = _cas_fluides(fluide="R290", charge_kg=charge, dernier_controle=None)
        assert decider_fluides(bon, res, jour) is None


def test_flu_1_3_decision_planifier_sous_contrat_ou_proposer_hors_contrat():
    jour = date(2026, 12, 1)

    # Contrôle encore à jour (il y a 8 mois pour une période de 12 mois) → aucune décision
    bon_ok, res_ok = _cas_fluides(
        fluide="R404A", charge_kg="12,34", dernier_controle=date(2026, 4, 15), formule=None
    )
    assert decider_fluides(bon_ok, res_ok, jour) is None

    # Dernier contrôle > 12 mois (2025-10-01) hors contrat à Vénissieux → proposer à 135,00 € HT
    bon_hc, res_hc = _cas_fluides(
        agence="Vénissieux",
        fluide="R404A",
        charge_kg="12,34",
        dernier_controle=date(2025, 10, 1),
        formule=None,
    )
    dec_hc = decider_fluides(bon_hc, res_hc, jour)
    assert dec_hc is not None
    assert dec_hc.type == "fluides"
    assert dec_hc.montant_cents == 13500
    assert dec_hc.issue == "a_valider"
    assert not dec_hc.lignes[0].offert
    assert any("memo_fluides_frigorigenes_2026.md" == c.document for c in dec_hc.clauses)
    assert any("for out-of-contract customers, it is a sale" in c.texte.lower() for c in dec_hc.clauses)

    # Même machine à Gennevilliers hors contrat → forfait 145,00 € HT
    bon_idf, res_idf = _cas_fluides(
        agence="Gennevilliers",
        fluide="R404A",
        charge_kg="12,34",
        dernier_controle=None,
        formule=None,
    )
    dec_idf = decider_fluides(bon_idf, res_idf, jour)
    assert dec_idf is not None and dec_idf.montant_cents == 14500

    # Machine ≥ 50 t (13 kg R404A = 51,0 t) contrôlée il y a 7 mois, client sous contrat Essentiel → à planifier (0 €)
    bon_ct, res_ct = _cas_fluides(
        agence="Gennevilliers",
        fluide="R404A",
        charge_kg="13",
        dernier_controle=date(2026, 4, 15),
        formule="Essentiel",
    )
    dec_ct = decider_fluides(bon_ct, res_ct, jour)
    assert dec_ct is not None
    assert dec_ct.montant_cents == 0
    assert dec_ct.lignes[0].offert is True
    assert dec_ct.issue == "valide"
    assert "6 mois" in dec_ct.motif
