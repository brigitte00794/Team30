"""Réglages de Dicte, lus dans les variables d'environnement de l'hébergeur (Railway).

Aucun secret n'est écrit dans le dépôt : MODEL_API_KEY n'existe que dans l'environnement (SOC-2.1).
"""
from datetime import date
from decimal import Decimal
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Reglages(BaseSettings):
    # Une variable vide (« DICTE_PRIX_ENTREE_USD_MJETONS= ») garde la valeur par défaut au lieu de planter.
    model_config = SettingsConfigDict(env_ignore_empty=True)

    # Clé de l'API du modèle (Meta, compatible OpenAI). Vide → analyse par règles.
    model_api_key: str = ""
    model_base_url: str = "https://api.meta.ai/v1"
    model_nom: str = "muse-spark-1.3"  # palier standard, jamais « -contributor »
    # « Aujourd'hui » pour la logique métier : date d'export des données, jamais date.today().
    dicte_aujourdhui: date = date(2026, 12, 1)
    # Plafond de dépense modèle de la journée, en dollars (SOC-2.2). Ne compte que si les prix sont connus.
    dicte_budget_usd: Decimal = Decimal("20")
    dicte_prix_entree_usd_mjetons: Decimal = Decimal("0")   # $ par million de jetons envoyés (0 = inconnu)
    dicte_prix_sortie_usd_mjetons: Decimal = Decimal("0")   # $ par million de jetons reçus (0 = inconnu)
    # Plafond en jetons de la journée : s'applique toujours, même sans prix connu.
    dicte_budget_jetons: int = 2_000_000


@lru_cache
def reglages() -> Reglages:
    return Reglages()
