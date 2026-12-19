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
