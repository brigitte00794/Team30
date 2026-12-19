# Design — 11 Mesure

`backend/app/mesure.py` ; calculs SQL DuckDB + appels à `decider_facture` pour valoriser (pas de moyenne).

```python
def fuite(con, jour) -> dict: ...              # par agence × type × formule : n, sans_facture, montant_cents
def factures_a_tort(con, jour) -> dict: ...
def a_facturer_lundi(con, jour) -> list[dict]: ...
def garanties_reclamables(con, jour) -> list[dict]: ...
def lot_de_controle(con, n=50, graine=42) -> dict: ...   # {mode, n, exacts, part_exacte, ecart_median_cents, ecarts: [...]}
def exemples(con) -> list[dict]: ...
```
Ordres de grandeur trouvés le matin (premier passage, avec une moyenne de facture et non la spec 04) — à remplacer par le
calcul ci-dessus : Lyon, ~30 % des dépannages hors contrat sans facture (~370 k€) et ~32 % des retours (~135 k€) entre
décembre 2024 et le 20 octobre 2026 ; Paris, 4 % ; 23 % des dépannages Premium lyonnais facturés ; ~127 dépannages lyonnais
hors contrat encore facturables. **Ne jamais afficher ces nombres en dur : l'écran lit `/api/direction`.**

Pour le lot de contrôle, la durée et les pièces du bon historique viennent du texte ; les pièces réelles sont dans
`pieces_utilisees.csv` (comparer aussi la pièce trouvée).

## Propriétés
- **P1** : chaque indicateur se recalcule à l'identique (même graine, même jour).
- **P2** : aucun chiffre de l'écran de direction n'est écrit en dur dans le front (recherche dans `frontend/src`).
