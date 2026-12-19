"""Les heures changent la facture ; au-delà de 8 h, elle attend un humain."""
import time

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app


@pytest.mark.parametrize("duree, cents, issue", [
    ("1 h 30", 55559, "valide"), ("3h", 68459, "valide"), ("10 h", 128659, "a_valider"), ("24h", 249059, "a_valider")])
def test_facture_selon_les_heures(duree, cents, issue):
    texte = ("Je sors du Comptoir du Coin Gare 48. Sur la chambre froide Glacéo, j'ai changé le régulateur, "
             f"référence REGUL-GLA-100. C'est reparti, {duree} sur place. Dépassement d'horaire : panne complexe.")
    with TestClient(app) as api:
        fin = time.time() + 30
        while not api.get("/api/health").json()["donnees_chargees"] and time.time() < fin:
            time.sleep(0.1)
        bon = api.post("/api/bons", json={"technicien": "E098", "texte": texte}).json()
    facture = next(d for d in bon["decisions"] if d["type"] == "facture")
    assert (facture["montant_cents"], facture["issue"]) == (cents, issue)
