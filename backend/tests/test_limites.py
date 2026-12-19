"""Spec 00 — tâche 2.2 : 20 bons par minute et par IP (SOC-2.2), bascule en mode règles visible (SOC-2.3)."""
import duckdb
import pytest
from fastapi.testclient import TestClient

from backend.app import config, limites, llm, main, validation

BON = {"technicien": "E059", "texte": "Pizzeria Fratelli, 1 h, ça marche."}


@pytest.fixture
def api(monkeypatch):
    # On teste la limite, pas le traitement : traiter_bon est remplacé par une réponse fixe,
    # et une base DuckDB vide suffit pour que la route ne réponde pas 503.
    monkeypatch.setitem(main.etat, "con", duckdb.connect())
    monkeypatch.setitem(main.etat, "donnees_chargees", True)
    monkeypatch.setattr(validation, "traiter_bon", lambda *args: {"bon": {"id": "BON-TEST"}})
    limites.limiteur.reset()
    yield TestClient(main.app)
    limites.limiteur.reset()


@pytest.fixture
def sans_cle(monkeypatch):
    monkeypatch.delenv("MODEL_API_KEY", raising=False)
    config.reglages.cache_clear()
    llm.remettre_a_zero()
    yield
    config.reglages.cache_clear()
    llm.remettre_a_zero()


def test_21_bons_en_une_minute_donnent_429(api):
    for _ in range(20):
        assert api.post("/api/bons", json=BON).status_code == 200
    r = api.post("/api/bons", json=BON)
    assert r.status_code == 429
    assert "20 bons par minute" in r.json()["detail"]
    assert r.headers["Retry-After"]                     # le front sait quand réessayer


def test_la_limite_est_par_adresse(api):
    # Derrière Railway, l'adresse du visiteur arrive dans X-Real-IP (posée par le proxy).
    for _ in range(20):
        api.post("/api/bons", json=BON, headers={"X-Real-IP": "203.0.113.1"})
    assert api.post("/api/bons", json=BON, headers={"X-Real-IP": "203.0.113.1"}).status_code == 429
    assert api.post("/api/bons", json=BON, headers={"X-Real-IP": "203.0.113.2"}).status_code == 200


def test_les_autres_routes_ne_sont_pas_limitees(api):
    for _ in range(21):
        api.post("/api/bons", json=BON)
    assert api.get("/api/health").status_code == 200
    assert api.get("/api/file").status_code == 200


def test_sans_cle_health_dit_regles(api, sans_cle):
    assert api.get("/api/health").json()["mode_modele"] == "regles"


def test_budget_atteint_health_dit_regles(api, sans_cle, monkeypatch):
    monkeypatch.setenv("MODEL_API_KEY", "cle-de-test")
    config.reglages.cache_clear()
    assert api.get("/api/health").json()["mode_modele"] == "modele"
    llm.compteur["jetons_entree"] = config.reglages().dicte_budget_jetons   # plafond du jour atteint
    assert api.get("/api/health").json()["mode_modele"] == "regles"


def test_plafond_par_defaut_20_dollars(sans_cle, monkeypatch):
    monkeypatch.delenv("DICTE_BUDGET_USD", raising=False)
    config.reglages.cache_clear()
    assert config.reglages().dicte_budget_usd == 20
