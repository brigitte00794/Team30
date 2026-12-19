# Design — 01 Données

`backend/app/donnees.py` : une connexion DuckDB unique, en lecture seule après chargement.

```python
def charger(dossier: Path = Path("data")) -> duckdb.DuckDBPyConnection: ...
def contrat_actif(con, client_ref: str, equipement_id: str | None, jour: date) -> Contrat | None: ...
def technicien(con, cle: str, agence: str | None = None) -> Technicien | None: ...
def visites(con, technicien_id: str, jour: date) -> list[Visite]: ...
```

## Lecture des fichiers
| Fichier | Options DuckDB `read_csv` |
|---|---|
| Paris (`*_idf_*`, `interventions_idf`, `devis`, `contrats`, `parc`, `stock/*`, `rh/*`) | `header=true, all_varchar=true` |
| Lyon (`clients_lyon_ebp`, `factures_lyon_ebp`, `interventions_lyon`) | `delim=';', header=true, all_varchar=true` (BOM géré par DuckDB) |

Conversions en SQL : nombres FR `replace(replace(x, ' ', ''), ',', '.')::DOUBLE` puis `round(*100)::BIGINT` ;
dates `coalesce(try_strptime(x,'%d/%m/%Y'), try_strptime(x,'%d/%m/%y'))` ; durées Lyon via
`parse_lyon_duration_minutes` de `examples/load_data.py` (enregistrée comme fonction Python DuckDB).

## Correspondances
- Intervention Lyon ↔ facture : `factures_lyon_ebp."Réf. bon" = interventions_lyon."N° bon"`.
- Intervention Paris ↔ facture : `factures_idf_sage.intervention_id`.
- Contrat d'une machine Paris : `parc_equipements.contrat_id` ; Lyon : contrat dont `client_ref = "Code client"` et `date_debut ≤ jour ≤ coalesce(date_fin, ∞)`.
- Technicien : `salaries.matricule` (Paris) ou `salaries.initiales` + `site` (Lyon).

## Propriétés
- **P1** : nombre de lignes chargées = nombre de lignes des fichiers (test sur chaque fichier).
- **P2** : `1 140,00` → `114000` centimes ; `0h34` → 34 ; `1h16` → 76.
