"""Chargement des données Brévane (Paris + Lyon) dans DuckDB, en mémoire.

On lit les CSV bruts de data/ en texte (all_varchar) : rien n'est écrit dans data/.
Les fichiers lyonnais (EBP) ont un séparateur « ; » et un BOM UTF-8, que DuckDB gère.
"""
from pathlib import Path

import duckdb

DOSSIER_DONNEES = Path(__file__).resolve().parents[2] / "data"

# Nom de la table DuckDB → fichier source (DON-1.1).
FICHIERS = {
    "clients_idf": "crm/clients_idf_sellsy.csv",
    "clients_lyon": "crm/clients_lyon_ebp.csv",
    "contrats": "contrats/contrats_maintenance.csv",
    "parc": "parc/parc_equipements.csv",
    "catalogue": "stock/catalogue_pieces.csv",
    "stock_magasins": "stock/stock_magasins.csv",
    "stock_vehicules": "stock/stock_vehicules.csv",
    "garanties_constructeur": "stock/garanties_constructeur.csv",
    "interventions_idf": "interventions/interventions_idf.csv",
    "interventions_lyon": "interventions/interventions_lyon.csv",
    "interventions_planifiees": "interventions/interventions_planifiees.csv",
    "pieces_utilisees": "interventions/pieces_utilisees.csv",
    "factures_idf": "finance/factures_idf_sage.csv",
    "factures_lyon": "finance/factures_lyon_ebp.csv",
    "salaries": "rh/salaries.csv",
    "planning": "rh/planning_techniciens.csv",
}
FICHIERS_LYON = {"clients_lyon", "interventions_lyon", "factures_lyon"}


def charger(dossier: Path = DOSSIER_DONNEES) -> duckdb.DuckDBPyConnection:
    """Charge les fichiers dans une base DuckDB en mémoire et renvoie la connexion."""
    con = duckdb.connect(":memory:")
    for table, chemin in FICHIERS.items():
        separateur = ";" if table in FICHIERS_LYON else ","
        con.execute(
            f"CREATE TABLE {table} AS SELECT * FROM read_csv(?, header=true, all_varchar=true, delim=?, quote='\"')",
            [str(dossier / chemin), separateur],
        )
    return con
