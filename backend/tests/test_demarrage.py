"""Spec 00 — tâche 3.1 : les données se chargent en tâche de fond au démarrage (SOC-3.1)."""
import time

from fastapi.testclient import TestClient

from backend.app import main
from backend.app.main import app


def test_les_donnees_finissent_chargees_en_moins_de_60_s():
    with TestClient(app) as client:  # « with » lance le démarrage (lifespan)
        # Pendant le chargement, /api/health répond déjà (rapide, sans attendre les données).
        assert client.get("/api/health").json()["ok"] is True
        debut = time.monotonic()
        while time.monotonic() - debut < 60:
            if client.get("/api/health").json()["donnees_chargees"]:
                break
            time.sleep(0.2)
        assert client.get("/api/health").json()["donnees_chargees"] is True
        assert main.etat["index"] is not None and len(main.etat["index"].clients) == 5381
