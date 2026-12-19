"""Spec 03 — tâche 1.1 : index de recherche des clients (noms normalisés) et des machines (RES-2.1, RES-2.2)."""
import time
from datetime import date
from decimal import Decimal

import pytest

from backend.app import donnees
from backend.app.retrouver import construire_index, normaliser_nom


@pytest.fixture(scope="module")
def index():
    con = donnees.charger()
    debut = time.perf_counter()
    idx = construire_index(con)
    idx.duree_s = time.perf_counter() - debut
    return idx


@pytest.mark.parametrize("brut, normalise", [
    ("SARL Le Comptoir de Jeanne", "comptoir jeanne"),
    ("BAR DE LA MAIRIE BIS 63", "bar mairie bis 63"),
    ("Pausa Café Lyon-5e", "pausa cafe lyon 5e"),
    ("Restaurant d'entreprise Campus Nord II 48", "restaurant entreprise campus nord ii 48"),
    ("", ""),
])
def test_normalisation_des_noms(brut, normalise):
    assert normaliser_nom(brut) == normalise


def test_tous_les_clients_paris_et_lyon(index):
    assert len(index.clients) == 5381
    assert set(index.textes_par_agence) == {"Gennevilliers", "Vénissieux"}
    assert len(index.textes_par_agence["Vénissieux"]) == 1229
    # Le texte de recherche réunit nom, enseigne et ville.
    assert index.textes["CLI-10000"] == "pausa cafe rungis pausa cafe rungis"
    assert index.clients["411LY0100"].agence == "Vénissieux"


def test_machines_par_client(index):
    machine = next(m for m in index.machines["CLI-10000"] if m.equipement_id == "EQ-100002")
    assert (machine.type, machine.marque, machine.localisation) == ("Chambre froide positive", "Polarys", "comptoir")
    assert (machine.fluide, machine.charge_kg, machine.contrat_id) == ("R404A", Decimal("12.34"), "CT-IDF-1491")
    assert machine.date_mise_en_service == date(2010, 11, 14)
    assert "chambre froide positive" in machine.texte and "polarys" in machine.texte


def test_charge_lyonnaise_et_charge_inconnue(index):
    lyon = index.machine("EQ-264891")
    assert lyon.charge_kg == Decimal("0.74")         # « 0,74 » dans le parc lyonnais
    assert index.machine("EQ-249616").charge_kg is None   # charge non renseignée : à lire sur la plaque
    assert index.machine("EQ-INCONNU") is None


def test_index_rapide(index):
    assert index.duree_s < 5
