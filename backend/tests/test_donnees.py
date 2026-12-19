"""Spec 01 — tâche 1.1 : charger() lit les 16 fichiers, gère les formats lyonnais et stocke l'argent en centimes."""
from datetime import date

import pytest

from backend.app import donnees
from examples.load_data import load_csv  # chargeur officiel du hackathon, pris comme référence


@pytest.fixture(scope="module")
def con():
    return donnees.charger()


def valeur(con, sql, *params):
    return con.execute(sql, list(params)).fetchone()[0]


@pytest.mark.parametrize("table", list(donnees.FICHIERS))
def test_aucune_ligne_perdue(con, table):
    # Propriété P1 : autant de lignes dans DuckDB que dans le fichier lu par le chargeur officiel.
    attendu = len(load_csv(donnees.FICHIERS[table]))
    assert valeur(con, f"SELECT count(*) FROM {table}") == attendu


@pytest.mark.parametrize("texte, centimes", [
    ("1 140,00", 114000), ("10 304,98", 1030498), ("9,79", 979),   # Lyon (EBP)
    ("1005.38", 100538), ("217.0", 21700), ("1600", 160000),       # Paris (Sage, catalogue)
    ("", None),
])
def test_centimes(con, texte, centimes):
    # Propriété P2 : montants en centimes entiers, sans passer par un float.
    assert valeur(con, "SELECT centimes(?)", texte) == centimes


@pytest.mark.parametrize("texte, minutes", [("0h34", 34), ("1h16", 76), ("45", 45)])
def test_duree_lyon(con, texte, minutes):
    assert valeur(con, "SELECT duree_min(?)", texte) == minutes


@pytest.mark.parametrize("texte, jour", [("13/07/22", date(2022, 7, 13)), ("18/11/2009", date(2009, 11, 18))])
def test_date_francaise(con, texte, jour):
    assert valeur(con, "SELECT date_fr(?)", texte) == jour


def test_colonnes_converties_sur_les_vraies_lignes(con):
    assert valeur(con, "SELECT total_ht_cents FROM factures_lyon WHERE \"N° pièce\" = 'LY-F2024-00089'") == 114000
    assert valeur(con, "SELECT duree_min FROM interventions_lyon WHERE \"N° bon\" = 'LY24-0001'") == 34
    assert valeur(con, "SELECT date_interv FROM interventions_lyon WHERE \"N° bon\" = 'LY24-0001'") == date(2024, 12, 2)
    assert valeur(con, "SELECT prix_vente_cents FROM catalogue WHERE ref = 'COMP-POL-100'") == 100538
    assert valeur(con, "SELECT montant_ht_cents FROM factures_idf WHERE numero = 'FA2024-000327'") == 160000


def test_aucun_montant_en_flottant(con):
    # DON-1.3 : toutes les colonnes *_cents sont des entiers.
    types = con.execute(
        "SELECT DISTINCT data_type FROM information_schema.columns WHERE column_name LIKE '%\\_cents' ESCAPE '\\'"
    ).fetchall()
    assert types == [("BIGINT",)]
