"""Spec 01 — tâche 2.1 : vues unifiées Paris + Lyon `clients`, `interventions`, `factures` (DON-2.1 à DON-2.3)."""
from datetime import date

import pytest

from backend.app import donnees


@pytest.fixture(scope="module")
def con():
    return donnees.charger()


def ligne(con, sql, *params):
    curseur = con.execute(sql, list(params))
    noms = [c[0] for c in curseur.description]
    return dict(zip(noms, curseur.fetchone()))


def test_clients_paris_et_lyon(con):
    assert ligne(con, "SELECT count(*) AS n FROM clients")["n"] == 4152 + 1229
    lyon = ligne(con, "SELECT * FROM clients WHERE ref = '411LY0100'")
    assert lyon == {"ref": "411LY0100", "nom": "Pausa Café Lyon-5e", "enseigne": None, "ville": "Lyon 5e",
                    "agence": "Vénissieux", "siret_normalise": "52747073509369"}
    paris = ligne(con, "SELECT * FROM clients WHERE ref = 'CLI-10000'")
    assert paris["agence"] == "Gennevilliers" and paris["enseigne"] == "Pausa Café"


def test_interventions_paris_et_lyon(con):
    assert ligne(con, "SELECT count(*) AS n FROM interventions")["n"] == 41277 + 12942
    lyon = ligne(con, "SELECT * FROM interventions WHERE id = 'LY24-0001'")
    assert lyon["agence"] == "Vénissieux" and lyon["date"] == date(2024, 12, 2)
    assert lyon["type"] == "depannage" and lyon["resultat"] == "resolu" and lyon["duree_sur_site_min"] == 34
    assert lyon["materiel_texte"] == "la plonge comptoir" and lyon["technicien"] == "RMA"
    paris = ligne(con, "SELECT * FROM interventions WHERE id = 'INT-IDF-2024-00001'")
    assert paris["equipement_id"] == "EQ-241156" and paris["duree_sur_site_min"] == 70
    assert paris["resultat"] == "piece_a_commander" and paris["texte"].startswith("condensateur de démarrage HS")


def test_lyon_identifiant_du_parc_dans_materiel(con):
    # 6 964 bons lyonnais ont un identifiant exact du parc dans « Matériel » : c'est la machine (et son contrat).
    avec_id = ligne(con, "SELECT * FROM interventions WHERE id = 'LY26-5536'")
    assert avec_id["equipement_id"] == "EQ-261728" and avec_id["materiel_texte"] is None
    sans_id = ligne(con, "SELECT * FROM interventions WHERE id = 'LY24-0001'")
    assert sans_id["equipement_id"] is None and sans_id["materiel_texte"] == "la plonge comptoir"
    n = ligne(con, "SELECT count(*) AS n FROM interventions WHERE agence = 'Vénissieux' AND equipement_id IS NOT NULL")
    assert n["n"] == 6964


def test_vocabulaire_commun(con):
    # Lyon (DEP, RETOUR, « piece a commander ») est ramené au vocabulaire de Paris et du contrat d'API.
    types = {t for (t,) in con.execute("SELECT DISTINCT type FROM interventions").fetchall()}
    assert types == {"depannage", "revisite", "controle_etancheite", "preventive", "installation", "visite_devis"}
    resultats = {r for (r,) in con.execute("SELECT DISTINCT resultat FROM interventions").fetchall()}
    assert resultats == {"resolu", "piece_a_commander", "non_resolu", "devis_a_faire", None}
    statuts = {s for (s,) in con.execute("SELECT DISTINCT statut FROM interventions").fetchall()}
    assert statuts == {"terminee", "client_absent", "annulee"}


def test_factures_paris_et_lyon(con):
    assert ligne(con, "SELECT count(*) AS n FROM factures")["n"] == 31663 + 9661
    lyon = ligne(con, "SELECT * FROM factures WHERE numero = 'LY-F2024-00089'")
    assert lyon == {"numero": "LY-F2024-00089", "agence": "Vénissieux", "date": date(2024, 12, 1),
                    "client_ref": "411LY0128", "intervention_id": None, "nature": "contrat", "montant_ht_cents": 114000}
    paris = ligne(con, "SELECT * FROM factures WHERE numero = 'FA2024-000327'")
    assert paris["montant_ht_cents"] == 160000 and paris["nature"] == "contrat"
