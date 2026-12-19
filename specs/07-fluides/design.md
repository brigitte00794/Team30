# Design — 07 Fluides

`backend/app/decisions/fluides.py`

```python
PRG = {"R404A": 3922, "R134a": 1430, "R452A": 2140, "R449A": 1397, "R290": 3, "R744": 1}
def teq_co2(charge_kg: Decimal, fluide: str) -> Decimal: return charge_kg * PRG[fluide] / 1000
def periode_mois(teq: Decimal) -> int | None: return 6 if teq >= 50 else 12 if teq >= 5 else None
def decider_fluides(bon: Bon, res: Resolution, jour: date) -> Decision | Question | None: ...
```
- Charge lyonnaise en virgule (`12,34`) : convertir avant calcul.
- Corrections terrain : table DuckDB `corrections_parc(equipement_id, champ, valeur, source, date)` lue en priorité.
- Clause : `memo_fluides_frigorigenes_2026.md` (seuils, PRG, « for out-of-contract customers, it is a sale »).

## Propriétés
- **P1** : 12,34 kg de R404A → 48,4 t → contrôle tous les 12 mois ; 13 kg → 51,0 t → tous les 6 mois.
- **P2** : R290 (propane) → jamais soumis.
