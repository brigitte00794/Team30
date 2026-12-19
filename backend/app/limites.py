"""Limite de débit (SOC-2.2) : au plus 20 bons par minute et par adresse IP sur POST /api/bons.

Pourquoi : chaque bon peut appeler le modèle et coûter des crédits ; un script qui enverrait
des bons en boucle viderait le budget du jour. Le plafond de dépense lui-même est dans llm.py
(budget_atteint → mode « regles »).

Le compteur est en mémoire (un seul service) : il repart de zéro à chaque redémarrage.
"""
from fastapi import Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

LIMITE_BONS = "20/minute"


def adresse_client(request: Request) -> str:
    """Adresse du visiteur. Derrière Railway, request.client.host est celle du proxy :
    l'adresse réelle arrive dans l'en-tête X-Real-IP, que le proxy de Railway pose lui-même
    (docs.railway.com, Public Networking). Hors Railway (tests, poste local), on garde client.host."""
    reelle = request.headers.get("x-real-ip", "").strip()
    return reelle or get_remote_address(request)


limiteur = Limiter(key_func=adresse_client)


def trop_de_requetes(request: Request, erreur: RateLimitExceeded) -> JSONResponse:
    """Réponse 429 au même format que les autres erreurs de l'API ({"detail": ...}),
    avec Retry-After (en secondes) pour que le front sache quand réessayer."""
    return JSONResponse(
        status_code=429,
        content={"detail": "Trop de bons envoyés : 20 bons par minute au plus. Réessayez dans une minute."},
        headers={"Retry-After": "60"},
    )
