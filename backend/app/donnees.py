"""Chargement des données Brévane (Paris + Lyon) dans DuckDB, en mémoire.

On lit les CSV bruts de data/ en texte (all_varchar) : rien n'est écrit dans data/.
Les fichiers lyonnais (EBP) ont un séparateur « ; » et un BOM UTF-8, que DuckDB gère.
"""
from pathlib import Path

import duckdb
from duckdb.sqltypes import BIGINT, VARCHAR

# Fonction officielle du hackathon pour les durées lyonnaises (« 1h16 » → 76, « 45 » → 45).
from examples.load_data import parse_lyon_duration_minutes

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

# Conversions en SQL, utilisables partout dans DuckDB (DON-1.2, DON-1.3).
MACROS = [
    # « 1 140,00 » (Lyon) ou « 1005.38 » (Paris) → centimes entiers. DECIMAL est exact : aucun float.
    """CREATE MACRO centimes(x) AS CAST(
         TRY_CAST(replace(replace(replace(trim(x), ' ', ''), chr(160), ''), ',', '.') AS DECIMAL(18, 2)) * 100
       AS BIGINT)""",
    # « 13/07/22 » ou « 18/11/2009 » → date (les deux formats coexistent à Lyon).
    """CREATE MACRO date_fr(x) AS CAST(CASE WHEN length(trim(x)) = 8
         THEN try_strptime(trim(x), '%d/%m/%y') ELSE try_strptime(trim(x), '%d/%m/%Y') END AS DATE)""",
]

# Colonnes converties ajoutées à chaque table : nom → expression SQL. Les colonnes brutes restent.
CONVERSIONS = {
    "clients_lyon": {
        "encours_cents": "centimes(\"Encours autorisé\")",
        "date_creation": "date_fr(\"Date création\")",
    },
    "factures_lyon": {
        "date_facture": "date_fr(\"Date\")",
        "total_ht_cents": "centimes(\"Total HT\")",
        "total_ttc_cents": "centimes(\"Total TTC\")",
        "date_echeance": "date_fr(\"Echéance\")",
        "date_reglement": "date_fr(\"Réglée le\")",
    },
    "interventions_lyon": {
        "date_demande": "try_strptime(\"Date demande\", '%d/%m/%Y %H:%M')",
        "date_interv": "date_fr(\"Date interv\")",
        "duree_min": "duree_min(\"Durée\")",
        "saisi_le": "date_fr(\"Saisi le\")",
    },
    "factures_idf": {
        "montant_ht_cents": "centimes(montant_ht)",
        "tva_cents": "centimes(tva)",
        "montant_ttc_cents": "centimes(montant_ttc)",
    },
    "contrats": {"prix_annuel_cents": "centimes(prix_annuel_ht)"},
    "catalogue": {"prix_achat_cents": "centimes(prix_achat_ht)", "prix_vente_cents": "centimes(prix_vente_ht)"},
    "garanties_constructeur": {
        "montant_reclame_cents": "centimes(montant_reclame_ht)",
        "avoir_cents": "centimes(avoir_ht)",
    },
}


def charger(dossier: Path = DOSSIER_DONNEES) -> duckdb.DuckDBPyConnection:
    """Charge les fichiers dans une base DuckDB en mémoire et renvoie la connexion."""
    con = duckdb.connect(":memory:")
    for macro in MACROS:
        con.execute(macro)
    con.create_function("duree_min", parse_lyon_duration_minutes, [VARCHAR], BIGINT)
    for table, chemin in FICHIERS.items():
        separateur = ";" if table in FICHIERS_LYON else ","
        con.execute(
            f"CREATE TABLE {table} AS SELECT * FROM read_csv(?, header=true, all_varchar=true, delim=?, quote='\"')",
            [str(dossier / chemin), separateur],
        )
    for table, colonnes in CONVERSIONS.items():
        ajouts = ", ".join(f"{expr} AS {nom}" for nom, expr in colonnes.items())
        con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT *, {ajouts} FROM {table}")
    return con
