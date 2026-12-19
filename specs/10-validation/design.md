# Design — 10 Validation

`backend/app/validation.py` ; stockage : tables DuckDB `bons`, `decisions`, `journal` (en mémoire + export JSON au
redémarrage facultatif ; une démo n'a pas besoin de persistance longue).

```python
DECISIONS = [decider_facture, decider_garantie, decider_piece, decider_fluides, decider_contrat, decider_devis, decider_message]
def traiter(con, bon, res, technicien, jour) -> list[Decision]:
    sorties = []
    for f in DECISIONS:
        try: sorties += as_list(f(...))
        except Exception as e: sorties.append(decision_erreur(f, e))
    for d in sorties: d.statut = "auto" if d.issue == "valide" else "en_attente"
    return sorties
```
Taux de cas traités seuls = décisions `auto` ÷ décisions produites (exposé dans `/api/direction`).

## Propriétés
- **P1** : une décision `bloque` renvoie 409 à `approuver`.
- **P2** : corriger la durée d'un bon recalcule sa facture.
- **P3** : après n'importe quelle suite d'actions, aucun fichier de `data/` n'a changé (empreinte SHA-256 avant / après).
