"""Spec 00 — tâche 2.1 : la clé vient uniquement de l'environnement (SOC-2.1, SOC-2.3)."""
import re
import subprocess
from pathlib import Path

from backend.app import config, main

RACINE = Path(__file__).resolve().parents[2]


def test_sans_cle_le_mode_est_regles(monkeypatch):
    monkeypatch.delenv("MODEL_API_KEY", raising=False)
    config.reglages.cache_clear()
    assert main.mode_modele() == "regles"


def test_avec_cle_le_mode_est_modele(monkeypatch):
    monkeypatch.setenv("MODEL_API_KEY", "cle-de-test")
    config.reglages.cache_clear()
    assert main.mode_modele() == "modele"
    config.reglages.cache_clear()


def test_aucun_secret_dans_le_depot():
    # Propriété P2 : aucune valeur de clé dans les fichiers suivis par git.
    fichiers = subprocess.run(["git", "ls-files"], cwd=RACINE, capture_output=True, text=True).stdout.split()
    motif = re.compile(r"MODEL_API_KEY[ \t]*=[ \t]*['\"]?[A-Za-z0-9_\-]{8,}|sk-[A-Za-z0-9]{20,}")
    for nom in fichiers:
        if nom.startswith("data/"):
            continue
        chemin = RACINE / nom
        if chemin.suffix in {".py", ".md", ".json", ".toml", ".txt", ".example", ".ts", ".tsx", ".mjs", ".yml", ".yaml", ""}:
            texte = chemin.read_text(encoding="utf-8", errors="ignore")
            assert not motif.search(texte), f"Secret possible dans {nom}"


def test_variable_vide_garde_la_valeur_par_defaut(monkeypatch):
    # Recopier .env.example tel quel dans Railway ne doit pas empêcher le démarrage.
    monkeypatch.setenv("DICTE_PRIX_ENTREE_USD_MJETONS", "")
    monkeypatch.setenv("DICTE_BUDGET_USD", "")
    config.reglages.cache_clear()
    r = config.reglages()
    assert r.dicte_prix_entree_usd_mjetons == 0 and r.dicte_budget_usd == 20
    config.reglages.cache_clear()


def test_numpy_dans_les_dependances_de_l_image():
    # DuckDB a besoin de numpy pour create_function ; sans lui, le chargement des données échoue sur Railway.
    exigences = (RACINE / "backend" / "requirements.txt").read_text(encoding="utf-8")
    assert re.search(r"^numpy==", exigences, re.M)
