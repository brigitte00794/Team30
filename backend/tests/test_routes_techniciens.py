"""Spec 01 — tâche 3.1 : /api/techniciens et /api/techniciens/{id}/visites (DON-3.1, CONTRAT-API)."""
import pytest
from fastapi.testclient import TestClient

from backend.app import donnees, main


@pytest.fixture(scope="module")
def client():
    # Données chargées une fois pour le module, sans attendre le démarrage en tâche de fond.
    main.etat["con"] = donnees.charger()
    main.etat["donnees_chargees"] = True
    yield TestClient(main.app)
    main.etat.update(con=None, donnees_chargees=False)


def test_liste_des_techniciens(client):
    r = client.get("/api/techniciens")
    assert r.status_code == 200
    techniciens = r.json()
    assert all(set(t) == {"id", "nom", "initiales", "agence"} for t in techniciens)
    par_id = {t["id"]: t for t in techniciens}
    assert par_id["E104"]["initiales"] == "RMA" and par_id["E104"]["agence"] == "Vénissieux"
    assert "E001" not in par_id   # la présidente n'est pas technicienne
    assert "E113" not in par_id   # technicien parti le 2025-04-29
    assert {t["agence"] for t in techniciens} == {"Gennevilliers", "Vénissieux"}


def test_visites_du_jour_d_un_technicien_lyonnais(client):
    r = client.get("/api/techniciens/E104/visites", params={"date": "2026-12-01"})
    assert r.status_code == 200
    visite = next(v for v in r.json() if v["planif_id"] == "PLAN-2026-0081")
    assert visite == {
        "planif_id": "PLAN-2026-0081", "creneau": "08:00-10:00", "client_nom": "Bar de la Mairie Bis 63",
        "client_ref": "411LY0450", "equipement_id": "EQ-249616", "type": "revisite", "priorite": "P1",
        "statut": "planifiee", "piece_attendue": "FLUID-UNI-170",
    }


def test_visites_triees_par_creneau_et_date_par_defaut(client):
    # Sans date : le « jour » de l'application (DICTE_AUJOURDHUI = 2026-12-01).
    visites = client.get("/api/techniciens/E072/visites").json()
    assert len(visites) == 4
    assert [v["creneau"] for v in visites] == sorted(v["creneau"] for v in visites)


def test_jour_sans_visite_et_technicien_inconnu(client):
    assert client.get("/api/techniciens/E104/visites", params={"date": "2026-12-25"}).json() == []
    assert client.get("/api/techniciens/E999/visites").status_code == 404


def test_503_tant_que_les_donnees_ne_sont_pas_chargees():
    sauvegarde = dict(main.etat)
    main.etat.update(con=None, donnees_chargees=False)
    try:
        assert TestClient(main.app).get("/api/techniciens").status_code == 503
    finally:
        main.etat.update(sauvegarde)
