"""Point d'entrée FastAPI de Dicte.

Un seul service (SOC-1.1) : l'API sous /api, et le front construit (frontend/dist) sous /.
Toute URL hors /api renvoie index.html pour que le routeur du front gère la page.
"""
import logging
import threading
from contextlib import asynccontextmanager, contextmanager
from dataclasses import asdict
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from pydantic import BaseModel
from fastapi.responses import FileResponse, HTMLResponse, Response

from slowapi.errors import RateLimitExceeded

from . import donnees, limites, llm, mesure, retrouver, validation
from .config import reglages

journal = logging.getLogger("dicte")
# Les messages de Dicte (durée et jetons de chaque appel au modèle, nouveaux essais, pannes) vont dans
# les journaux de Railway. Les autres bibliothèques restent au niveau par défaut (avertissements).
logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
journal.setLevel(logging.INFO)

VERSION = "0.1.0"
RACINE = Path(__file__).resolve().parents[2]       # racine du dépôt
DOSSIER_FRONT = RACINE / "frontend" / "dist"        # sortie de « npm run build »

# État partagé du service : la connexion DuckDB arrive quand le chargement est fini.
etat = {"donnees_chargees": False, "con": None, "index": None}


def _charger_en_fond() -> None:
    """Charge data/ sans bloquer le démarrage : /api/health répond pendant ce temps (SOC-3.1)."""
    try:
        etat["con"] = donnees.charger()
        etat["index"] = retrouver.construire_index(etat["con"])   # recherche clients / machines (spec 03)
        etat["donnees_chargees"] = True
        journal.info("Données chargées")
    except Exception:  # on journalise, le service reste en ligne et l'indique dans /api/health
        journal.exception("Échec du chargement des données")
        return
    try:   # chiffres de la direction (spec 11) : prêts avant le premier écran, sans bloquer les bons
        mesure.prechauffer(etat["con"].cursor(), etat["index"], reglages().dicte_aujourdhui)
        journal.info("Chiffres de la direction calculés")
    except Exception:
        journal.exception("Échec du calcul des chiffres de la direction")


@asynccontextmanager
async def demarrage(_app: FastAPI):
    if not etat["donnees_chargees"]:
        threading.Thread(target=_charger_en_fond, daemon=True).start()
    yield


app = FastAPI(title="Dicte", version=VERSION, lifespan=demarrage)
# Limite de débit (SOC-2.2) : 20 bons par minute et par IP, au-delà 429.
app.state.limiter = limites.limiteur
app.add_exception_handler(RateLimitExceeded, limites.trop_de_requetes)


def mode_modele() -> str:
    """« regles » si pas de clé, budget atteint ou API en panne ; sinon « modele » (SOC-2.3)."""
    return llm.mode()


@app.get("/api/health")
def health() -> dict:
    return {
        "ok": True,
        "version": VERSION,
        "donnees_chargees": etat["donnees_chargees"],
        "mode_modele": mode_modele(),
    }


@contextmanager
def erreurs_http():
    """Traduit les erreurs métier en codes HTTP : inconnu → 404, interdit → 409, saisie invalide → 422."""
    try:
        yield
    except validation.Introuvable as erreur:
        raise HTTPException(status_code=404, detail=str(erreur))
    except validation.Interdit as erreur:
        raise HTTPException(status_code=409, detail=str(erreur))
    except ValueError as erreur:
        raise HTTPException(status_code=422, detail=str(erreur))


def base():
    """Curseur DuckDB propre à la requête (une requête = un fil). 503 tant que les données chargent."""
    if not etat["donnees_chargees"]:
        raise HTTPException(status_code=503, detail="Données en cours de chargement, réessayez dans quelques secondes")
    return etat["con"].cursor()


@app.get("/api/techniciens")
def liste_techniciens() -> list[dict]:
    """Techniciens de terrain présents aujourd'hui (DON-3.1)."""
    return [
        {"id": t.matricule, "nom": t.nom, "initiales": t.initiales, "agence": t.agence}
        for t in donnees.techniciens(base(), reglages().dicte_aujourdhui)
    ]


@app.get("/api/techniciens/{matricule}/visites")
def visites_du_jour(matricule: str, jour: date | None = Query(None, alias="date")) -> list[dict]:
    """Visites planifiées d'un technicien ; sans date, le « jour » de l'application (DICTE_AUJOURDHUI)."""
    con = base()
    if donnees.technicien(con, matricule) is None:
        raise HTTPException(status_code=404, detail=f"Technicien inconnu : {matricule}")
    return [asdict(v) for v in donnees.visites(con, matricule, jour or reglages().dicte_aujourdhui)]


class DemandeBon(BaseModel):
    technicien: str                 # matricule (E059) ou initiales
    texte: str                      # ce que le technicien a dicté
    planif_id: str | None = None    # visite planifiée choisie dans la liste du jour


@app.post("/api/bons")
@limites.limiteur.limit(limites.LIMITE_BONS)   # request est requis par slowapi pour lire l'adresse
def creer_bon(request: Request, demande: DemandeBon) -> dict:
    """Le technicien envoie son bon : {bon, questions, decisions} (CONTRAT-API, specs 02 à 10)."""
    if not demande.texte.strip():
        raise HTTPException(status_code=422, detail="Le texte du bon est vide")
    con = base()
    with erreurs_http():
        return validation.traiter_bon(con, etat["index"], demande.technicien, demande.texte, demande.planif_id)


class Reponse(BaseModel):
    question_id: str
    valeur: str


@app.post("/api/bons/{bon_id}/reponses")
def repondre(bon_id: str, reponse: Reponse) -> dict:
    """Le technicien répond à une question : le bon est complété et les décisions recalculées (CMP-2.3)."""
    con = base()
    with erreurs_http():
        return validation.repondre(con, etat["index"], bon_id, reponse.question_id, reponse.valeur)


@app.get("/api/file")
def file(statut: str | None = None, type: str | None = None) -> list[dict]:
    """File du bureau : décisions filtrées par statut et type, montant décroissant (VAL-2.1)."""
    base()
    return validation.file(statut or None, type or None)


class Action(BaseModel):
    action: str                     # approuver, refuser ou corriger
    champs: dict | None = None      # corriger : {client, machine, pieces: [{index, ref}], duree_sur_site_min}
    motif: str | None = None        # refuser : obligatoire


@app.post("/api/decisions/{decision_id}")
def agir(decision_id: str, action: Action):
    """Approuver, refuser (motif) ou corriger une décision ; une décision bloquée ne s'approuve pas (409)."""
    con = base()
    with erreurs_http():
        return validation.agir(con, etat["index"], decision_id, action.action, action.champs, action.motif)


@app.get("/api/export/factures.csv")
def export_factures(agence: str | None = None) -> Response:
    """Factures approuvées ou automatiques : Sage (Gennevilliers), EBP (Vénissieux), ou tout (VAL-3.1)."""
    with erreurs_http():
        contenu, nom = validation.export_factures(agence or None)
    return Response(contenu, media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{nom}"'})


@app.get("/api/exemples")
def exemples() -> list[dict]:
    """Cinq vrais bons lyonnais historiques pour la démo : {texte, technicien, attendu} (MES-3.4)."""
    return mesure.exemples(base())


@app.get("/api/direction")
def direction() -> dict:
    """Fuite, à facturer lundi, garanties, fluides, taux automatique, lot de contrôle (spec 11, CONTRAT-API)."""
    return mesure.direction(base(), etat["index"], reglages().dicte_aujourdhui)


@app.get("/api/direction/{indicateur}/details")
def details_indicateur(indicateur: str, page: int = Query(1, ge=1), taille: int = Query(50, ge=1, le=1000)) -> dict:
    """Les lignes sources d'un chiffre de l'écran direction, page par page (MES-1.4)."""
    con = base()
    try:
        return mesure.details(con, etat["index"], reglages().dicte_aujourdhui, indicateur, page, taille)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Indicateur inconnu : {indicateur}")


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
