"""Spec 00 — tâche 1.1 : /api/health répond au contrat (SOC-1.4) et le front est servi sous / (SOC-1.1)."""
import time

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_respecte_le_contrat():
    debut = time.perf_counter()
    r = client.get("/api/health")
    duree_ms = (time.perf_counter() - debut) * 1000
    assert r.status_code == 200
    corps = r.json()
    assert set(corps) == {"ok", "version", "donnees_chargees", "mode_modele"}
    assert corps["ok"] is True
    assert isinstance(corps["donnees_chargees"], bool)
    assert corps["mode_modele"] in {"modele", "regles"}
    assert duree_ms < 200  # SOC-1.4


def test_route_inconnue_hors_api_renvoie_une_page():
    # Repli index.html : une URL du front (ex. /bureau) ne doit jamais tomber en 404.
    r = client.get("/bureau")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]


def test_route_api_inconnue_reste_un_404_json():
    r = client.get("/api/nexiste-pas")
    assert r.status_code == 404
