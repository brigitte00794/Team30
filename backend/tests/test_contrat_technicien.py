"""Spec 01 — tâche 2.2 : contrat_actif() (DON-2.4) et technicien() par matricule ou initiales + site (DON-2.5)."""
from datetime import date

import pytest

from backend.app import donnees
from backend.app.donnees import Contrat, Technicien, contrat_actif, technicien

JOUR = date(2026, 12, 1)


@pytest.fixture(scope="module")
def con():
    return donnees.charger()


# --- contrat_actif ---------------------------------------------------------------------------------

def test_client_lyonnais_sous_confort(con):
    # CT-LY-0017 : Confort, depuis le 2016-11-01, actif (reconduction tacite). Machine inconnue → contrat du client.
    c = contrat_actif(con, "411LY0100", None, JOUR)
    assert c == Contrat(id="CT-LY-0017", formule="Confort", client_ref="411LY0100",
                        date_debut=date(2016, 11, 1), date_fin=None, source="client")


def test_machine_liee_au_contrat_dans_le_parc(con):
    c = contrat_actif(con, "CLI-10000", "EQ-100002", JOUR)
    assert (c.id, c.formule, c.source) == ("CT-IDF-1491", "Premium", "machine")


def test_machine_hors_contrat_meme_si_le_client_en_a_un(con):
    # « The contract covers the equipment linked to the contract in the installed base file. »
    # EQ-287394 n'est liée à aucun contrat, alors que son client CLI-22010 a CT-IDF-1165 (Essentiel).
    assert contrat_actif(con, "CLI-22010", "EQ-287394", JOUR) is None


def test_contrat_resilie_ne_couvre_plus_apres_sa_fin(con):
    # CT-LY-0018 : Premium du 2021-07-01 au 2025-06-30, résilié.
    assert contrat_actif(con, "411LY0102", None, date(2025, 6, 30)).formule == "Premium"
    assert contrat_actif(con, "411LY0102", None, date(2025, 7, 1)) is None
    assert contrat_actif(con, "411LY0102", None, date(2021, 6, 30)) is None


def test_client_sans_contrat(con):
    assert contrat_actif(con, "CLIENT-INCONNU", None, JOUR) is None


# --- technicien ------------------------------------------------------------------------------------

def test_par_matricule(con):
    t = technicien(con, "E104")
    assert t == Technicien(matricule="E104", nom=t.nom, initiales="RMA", agence="Vénissieux", poste="Technicien frigoriste")


def test_memes_initiales_sur_deux_sites(con):
    # RMA : E004 (Gennevilliers, directrice commerciale) et E104 (Vénissieux, technicien). Seul E104 est technicien.
    assert technicien(con, "RMA", "Vénissieux").matricule == "E104"
    assert technicien(con, "RMA", "Gennevilliers") is None
    # SLE : E007 (Gennevilliers, RH) et E109 (Vénissieux, technicien) → les initiales Lyon donnent E109.
    assert technicien(con, "SLE", "Vénissieux").matricule == "E109"


def test_memes_initiales_sur_le_meme_site_sans_date_est_ambigu(con):
    # DDE : E094 et E101, tous deux techniciens frigoristes à Vénissieux → on ne devine pas.
    assert technicien(con, "DDE", "Vénissieux") is None


def test_le_planning_du_jour_leve_l_ambiguite(con):
    # LY24-0179 (DDE, 2024-12-26) : seul E094 travaillait ce jour-là d'après planning_techniciens.csv.
    assert technicien(con, "DDE", "Vénissieux", date(2024, 12, 26)).matricule == "E094"


def test_inconnu(con):
    assert technicien(con, "ZZZ") is None
