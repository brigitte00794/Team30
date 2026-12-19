# Tâches — 10 Validation

- [x] 1.1 `traiter()` : toutes les décisions, statuts, erreurs isolées ; branché sur `POST /api/bons`
  - _Exigences : VAL-1.1, VAL-1.2, VAL-1.4_
  - 20 min · S · P1
- [x] 2.1 `GET /api/file`, `POST /api/decisions/{id}` (approuver, refuser, corriger + recalcul), bloqué non approuvable
  - Test : propriétés P1, P2
  - _Exigences : VAL-1.3, VAL-2.1, VAL-2.2_
  - 30 min · S · P1
- [x] 2.2 Journal en ajout seul
  - _Exigences : VAL-2.3_
  - 10 min · S · P2
- [x] 3.1 Export CSV factures (EBP / Sage), aucune écriture dans `data/`
  - Test : propriété P3
  - _Exigences : VAL-3.1, VAL-3.2_
  - 15 min · S · P2
