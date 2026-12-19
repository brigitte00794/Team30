"""Spec 02 — tâche 1.3 : analyseur de secours par règles (P3 : sans clé, durée, pièce et résultat corrects)."""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from backend.app import comprendre, config, llm
from backend.app.comprendre import Lecture, lire_par_regles, normaliser

BONS = json.loads((Path(__file__).parent / "bons_exemples.json").read_text(encoding="utf-8"))


@pytest.fixture
def sans_cle(monkeypatch):
    monkeypatch.delenv("MODEL_API_KEY", raising=False)
    config.reglages.cache_clear()
    llm.remettre_a_zero()
    yield
    config.reglages.cache_clear()


@pytest.mark.parametrize("bon", BONS, ids=[b["id"] for b in BONS])
def test_p3_sans_cle_duree_pieces_resultat(sans_cle, bon):
    lecture = comprendre.comprendre(bon["texte"])
    attendu = Lecture.model_validate(bon["attendu"])
    assert lecture.source == "regles"
    assert lecture.duree_sur_site_min == attendu.duree_sur_site_min
    assert lecture.resultat == attendu.resultat
    # Pièces : même nombre ; la mention trouvée par les règles (« Pompe ») est dans la mention attendue
    # (« Pompe de vidange ») ou l'inverse ; même statut « manquante ».
    assert len(lecture.pieces) == len(attendu.pieces), [p.mention for p in lecture.pieces]
    for voulu in attendu.pieces:
        assert any((normaliser(p.mention) in normaliser(voulu.mention) or normaliser(voulu.mention) in normaliser(p.mention))
                   and p.manquante == voulu.manquante for p in lecture.pieces), (voulu, lecture.pieces)
    # Le reste de ce que les règles savent lire.
    assert lecture.retour_prevu == attendu.retour_prevu
    assert lecture.type_visite == attendu.type_visite
    assert (lecture.fluide, lecture.charge_kg) == (attendu.fluide, attendu.charge_kg)
    # P1 vaut aussi pour les règles : chaque champ rempli est cité mot à mot.
    for champ in comprendre.CHAMPS_CITES:
        if getattr(lecture, champ) is not None:
            assert any(c.champ == champ and normaliser(c.extrait) in normaliser(bon["texte"]) for c in lecture.citations)


@pytest.mark.parametrize("texte, minutes", [
    ("1 h 20 sur place", 80), ("1h20", 80), ("0h34", 34), ("2h", 120), ("1 heure", 60),
    ("une heure vingt", 80), ("une heure et demie", 90), ("deux heures et quart", 135), ("une demi-heure", 30),
    ("trois quarts d'heure", 45), ("un quart d'heure", 15), ("vingt minutes", 20), ("45 min", 45), ("40 minutes", 40),
    ("T° ok après 40 min", None), ("rien sur la durée", None),
])
def test_durees_a_l_oral(texte, minutes):
    assert lire_par_regles(texte).duree_sur_site_min == minutes


@pytest.mark.parametrize("texte, resultat", [
    ("il me manquait le joint", "piece_a_commander"), ("faut faire un devis de remplacement", "devis_a_faire"),
    ("c est reparti", "resolu"), ("c’est reparti", "resolu"),
    ("non résolu, je repasse", "non_resolu"), ("ça marche", "resolu"), ("c'est reparti", "resolu"), ("bla", None),
])
def test_resultat(texte, resultat):
    assert lire_par_regles(texte).resultat == resultat


def test_jargon_et_client_absent():
    lecture = lire_par_regles("Client absent, personne. Le compresso et le ventilo du condenseur sont à surveiller.")
    assert lecture.client_absent is True
    assert [p.mention.lower() for p in lecture.pieces] == ["compresso", "ventilo"]


def test_charge_seulement_si_lue_sur_la_plaque():
    assert lire_par_regles("Ajout 0,3 kg de R404A.").charge_kg is None
    lecture = lire_par_regles("Plaque : 12,34 kg de R404A")
    assert (lecture.charge_kg, lecture.fluide) == (Decimal("12.34"), "R404A")


@pytest.mark.parametrize("texte", [
    "Besoin pompe de vidange POMPE-POL-100, non dispo. Mise en sécurité, revisite. Durée 0h43.",
    "Besoin électrovanne d'arrivée d'eau ELECV-KAL-100, non dispo. Mise en sécurité, revisite.",
    "pas la piece (REGUL-VUL-100) dans le kit, a commander.",
])
def test_piece_non_disponible_est_manquante(texte):
    # Bons lyonnais réels (lot de contrôle, spec 11) : la pièce n'est pas posée, elle ne se facture pas.
    lecture = lire_par_regles(texte)
    assert lecture.pieces and all(p.manquante for p in lecture.pieces)
