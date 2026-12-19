"""Point d'entrée FastAPI de Dicte.

Un seul service (SOC-1.1) : l'API sous /api, et le front construit (frontend/dist) sous /.
Toute URL hors /api renvoie index.html pour que le routeur du front gère la page.
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse

from .config import reglages

VERSION = "0.1.0"
RACINE = Path(__file__).resolve().parents[2]       # racine du dépôt
DOSSIER_FRONT = RACINE / "frontend" / "dist"        # sortie de « npm run build »

app = FastAPI(title="Dicte", version=VERSION)

# État partagé du service, rempli au démarrage (voir tâche 3.1 : chargement des données).
etat = {"donnees_chargees": False}


def mode_modele() -> str:
    """« modele » si une clé est configurée, sinon « regles » (bascule SOC-2.3)."""
    return "modele" if reglages().model_api_key else "regles"


@app.get("/api/health")
def health() -> dict:
    return {
        "ok": True,
        "version": VERSION,
        "donnees_chargees": etat["donnees_chargees"],
        "mode_modele": mode_modele(),
    }


# Page affichée tant que le front n'est pas construit : elle dit la vérité, sans faux résultat.
PAGE_ATTENTE = """<!doctype html><html lang="fr"><meta charset="utf-8"><title>Dicte</title>
<body style="font-family:system-ui;padding:2rem"><h1>Dicte</h1>
<p>L'API est en ligne. État : <a href="/api/health">/api/health</a>.</p></body></html>"""


@app.get("/{chemin:path}", include_in_schema=False)
def front(chemin: str):
    # Une route /api inconnue reste une vraie erreur 404 (pas de page HTML).
    if chemin.startswith("api/") or chemin == "api":
        raise HTTPException(status_code=404, detail="Route inconnue")
    fichier = (DOSSIER_FRONT / chemin).resolve()
    # Fichier statique du front (js, css, images), sans sortir du dossier dist.
    if chemin and fichier.is_file() and DOSSIER_FRONT.resolve() in fichier.parents:
        return FileResponse(fichier)
    index = DOSSIER_FRONT / "index.html"
    if index.is_file():
        return FileResponse(index)
    return HTMLResponse(PAGE_ATTENTE)
