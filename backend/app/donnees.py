"""Chargement des données Brévane (Paris + Lyon) dans DuckDB, en mémoire.

On lit les CSV bruts de data/ en texte (all_varchar) : rien n'est écrit dans data/.
Les fichiers lyonnais (EBP) ont un séparateur « ; » et un BOM UTF-8, que DuckDB gère.
"""
from dataclasses import dataclass
from datetime import date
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


# Vues unifiées Paris + Lyon (DON-2.1 à DON-2.3) : toutes les décisions lisent ces vues.
# Paris = agence de Gennevilliers (Sellsy, Sage, application) ; Lyon = agence de Vénissieux (EBP, bons papier).
# Le vocabulaire lyonnais (DEP, RETOUR, « piece a commander »…) est ramené à celui de Paris.
VUES = [
    """CREATE VIEW clients AS
       SELECT id_client AS ref, raison_sociale AS nom, nullif(trim(enseigne_groupe), '') AS enseigne, ville,
              'Gennevilliers' AS agence, replace(siret, ' ', '') AS siret_normalise
       FROM clients_idf
       UNION ALL
       SELECT "Code", "Nom", NULL, "Ville", 'Vénissieux', replace("Siret", ' ', '')
       FROM clients_lyon""",
    """CREATE VIEW interventions AS
       SELECT intervention_id AS id, 'Gennevilliers' AS agence, CAST(debut_intervention AS DATE) AS date,
              client_ref, nullif(trim(equipement_id), '') AS equipement_id, NULL AS materiel_texte, type,
              nullif(trim(resultat), '') AS resultat, statut,
              TRY_CAST(duree_sur_site_min AS INTEGER) AS duree_sur_site_min, technicien, compte_rendu AS texte
       FROM interventions_idf
       UNION ALL
       -- Plus d'un bon lyonnais sur deux porte dans « Matériel » l'identifiant exact du parc (EQ-…) :
       -- c'est alors la machine, et son contrat ; sinon c'est une description libre (« la plonge »).
       SELECT "N° bon", 'Vénissieux', date_interv, "Code client",
              CASE WHEN regexp_full_match(trim("Matériel"), 'EQ-[0-9]+') THEN trim("Matériel") END,
              CASE WHEN NOT regexp_full_match(trim("Matériel"), 'EQ-[0-9]+') THEN "Matériel" END,
              CASE "Type" WHEN 'DEP' THEN 'depannage' WHEN 'RETOUR' THEN 'revisite'
                          WHEN 'CTRL FLUIDE' THEN 'controle_etancheite' WHEN 'PREV' THEN 'preventive'
                          WHEN 'INSTAL' THEN 'installation' WHEN 'VISITE' THEN 'visite_devis' END,
              replace(nullif(trim("Résultat"), ''), ' ', '_'), replace(lower("Etat"), ' ', '_'),
              CAST(duree_min AS INTEGER), "Tech", "Observations"
       FROM interventions_lyon""",
    """CREATE VIEW factures AS
       SELECT numero, 'Gennevilliers' AS agence, CAST(date_facture AS DATE) AS date, client_ref,
              nullif(trim(intervention_id), '') AS intervention_id, nature, montant_ht_cents
       FROM factures_idf
       UNION ALL
       SELECT "N° pièce", 'Vénissieux', date_facture, "Code client", nullif(trim("Réf. bon"), ''),
              lower("Nature"), total_ht_cents
       FROM factures_lyon""",
]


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
    for vue in VUES:
        con.execute(vue)
    return con


# --- Contrat qui couvre une machine ou un client (DON-2.4) -----------------------------------------

@dataclass(frozen=True)
class Contrat:
    id: str
    formule: str              # Essentiel, Confort ou Premium
    client_ref: str
    date_debut: date
    date_fin: date | None     # None : contrat en cours, sans date de fin
    source: str               # « machine » (lien du parc) ou « client » (machine inconnue)


def _contrat(con, filtre: str, valeur: str, jour: date, source: str) -> Contrat | None:
    """Contrat qui correspond au filtre et qui est en vigueur le jour donné (début ≤ jour ≤ fin)."""
    ligne = con.execute(
        f"""SELECT contrat_id, formule, client_ref, CAST(date_debut AS DATE), CAST(nullif(date_fin, '') AS DATE)
            FROM contrats
            WHERE {filtre} = ? AND CAST(date_debut AS DATE) <= ?
              AND (nullif(date_fin, '') IS NULL OR CAST(date_fin AS DATE) >= ?)""",
        [valeur, jour, jour],
    ).fetchone()
    return Contrat(*ligne, source=source) if ligne else None


def contrat_actif(con, client_ref: str | None, equipement_id: str | None, jour: date) -> Contrat | None:
    """Contrat en vigueur pour cette machine, ou à défaut pour ce client, le jour donné.

    Clause (conditions_contrats_2026.md) : « The contract covers the equipment linked to the contract
    in the installed base file (contrat_id column). » Donc une machine connue du parc sans contrat
    n'est pas couverte, même si son client a un contrat. Si la machine est inconnue (bon lyonnais
    en texte libre), on prend le contrat du client : la résolution (spec 03) en baisse la confiance.
    """
    if equipement_id:
        ligne = con.execute(
            "SELECT nullif(trim(contrat_id), '') FROM parc WHERE equipement_id = ?", [equipement_id]
        ).fetchone()
        if ligne is not None:  # machine connue du parc : seul son propre contrat compte
            return _contrat(con, "contrat_id", ligne[0], jour, "machine") if ligne[0] else None
    if not client_ref:
        return None
    return _contrat(con, "client_ref", client_ref, jour, "client")


# --- Technicien par matricule ou initiales + site (DON-2.5) ----------------------------------------

@dataclass(frozen=True)
class Technicien:
    matricule: str
    nom: str
    initiales: str
    agence: str               # Gennevilliers ou Vénissieux
    poste: str


# Postes qui interviennent chez les clients : les initiales des autres salariés ne comptent pas.
POSTES_TERRAIN = (
    "Technicien frigoriste",
    "Technicien cuisine professionnelle",
    "Monteur frigoriste installation",
    "Chef d'équipe technique",
)


def technicien(con, cle: str, agence: str | None = None, jour: date | None = None) -> Technicien | None:
    """Retrouve un technicien par matricule (« E104 ») ou par initiales (« RMA ») et agence.

    Les initiales ne sont pas uniques, même dans une agence (DDE = E094 et E101 à Vénissieux).
    S'il reste plusieurs candidats et qu'on connaît le jour, on garde celui qui travaillait ce jour-là
    (planning_techniciens.csv). S'il en reste encore plusieurs, on ne devine pas : None.
    """
    cle = cle.strip().upper()
    places = ", ".join("?" for _ in POSTES_TERRAIN)
    lignes = con.execute(
        f"""SELECT matricule, prenom || ' ' || nom, initiales, site, poste FROM salaries
            WHERE poste IN ({places})
              AND (matricule = ? OR (initiales = ? AND (CAST(? AS VARCHAR) IS NULL OR site = ?)))""",
        [*POSTES_TERRAIN, cle, cle, agence, agence],
    ).fetchall()
    if len(lignes) > 1 and jour is not None:
        au_travail = {
            m for (m,) in con.execute(
                "SELECT matricule FROM planning WHERE CAST(date AS DATE) = ? AND statut = 'travail'", [jour]
            ).fetchall()
        }
        lignes = [l for l in lignes if l[0] in au_travail]
    return Technicien(*lignes[0]) if len(lignes) == 1 else None


def techniciens(con, jour: date) -> list[Technicien]:
    """Techniciens de terrain présents le jour donné (entrés avant, pas encore partis), par agence puis nom."""
    places = ", ".join("?" for _ in POSTES_TERRAIN)
    lignes = con.execute(
        f"""SELECT matricule, prenom || ' ' || nom, initiales, site, poste FROM salaries
            WHERE poste IN ({places}) AND CAST(date_entree AS DATE) <= ?
              AND (nullif(date_sortie, '') IS NULL OR CAST(date_sortie AS DATE) > ?)
            ORDER BY site, nom, prenom""",
        [*POSTES_TERRAIN, jour, jour],
    ).fetchall()
    return [Technicien(*l) for l in lignes]


# --- Visites planifiées du 1er au 5 décembre 2026 (DON-3.1) ----------------------------------------

@dataclass(frozen=True)
class Visite:
    planif_id: str
    creneau: str              # ex. « 08:00-10:00 »
    client_nom: str
    client_ref: str
    equipement_id: str
    type: str                 # depannage, revisite ou preventive
    priorite: str
    statut: str               # planifiee, en_cours ou en_attente_piece
    piece_attendue: str | None


def visites(con, matricule: str, jour: date) -> list[Visite]:
    """Visites planifiées d'un technicien pour un jour (interventions_planifiees.csv), triées par créneau."""
    lignes = con.execute(
        """SELECT planif_id, creneau_prevu, client_nom, client_ref, equipement_id, type, priorite, statut,
                  nullif(trim(piece_attendue), '')
           FROM interventions_planifiees
           WHERE technicien = ? AND CAST(date_prevue AS DATE) = ?
           ORDER BY creneau_prevu, planif_id""",
        [matricule, jour],
    ).fetchall()
    return [Visite(*l) for l in lignes]


def visite(con, planif_id: str) -> Visite | None:
    """Une visite planifiée par son identifiant (PLAN-2026-…)."""
    ligne = con.execute(
        """SELECT planif_id, creneau_prevu, client_nom, client_ref, equipement_id, type, priorite, statut,
                  nullif(trim(piece_attendue), '')
           FROM interventions_planifiees WHERE planif_id = ?""",
        [planif_id],
    ).fetchone()
    return Visite(*ligne) if ligne else None


def date_prevue(con, planif_id: str) -> date | None:
    """Jour prévu d'une visite planifiée (le bon dicté pour cette visite porte cette date)."""
    ligne = con.execute(
        "SELECT CAST(date_prevue AS DATE) FROM interventions_planifiees WHERE planif_id = ?", [planif_id]
    ).fetchone()
    return ligne[0] if ligne else None
