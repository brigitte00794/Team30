# Design — 08 Vente

`backend/app/decisions/vente.py`
```python
PRIX_CONTRAT = {"Essentiel": (48000, 6000), "Confort": (89000, 11000), "Premium": (145000, 19000)}  # (base, par machine) en centimes
def decider_contrat(con, bon, res, jour) -> Decision | None: ...
def decider_devis(con, bon, res, jour) -> Decision | None: ...
```
- Nombre de machines : `count(*)` du parc du client.
- Payé sur 12 mois : somme des factures de nature intervention du client (vue `factures`).
- Phrase type : « Sur 12 mois, <client> a payé <X> € pour <n> dépannages. En Confort (<Y> € par an), le déplacement et la
  main-d'œuvre auraient été inclus. »
- Clause : `conditions_contrats_2026.md` (tableau des formules ; « sales reps may grant up to a 10% discount »).

## Propriétés
- **P1** : client avec 2 dépannages → pas de proposition ; 3 → proposition.
- **P2** : le devis n'a aucun prix de fourniture rempli.
