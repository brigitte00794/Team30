---
applyTo: "backend/**,Dockerfile,railway.json,render.yaml,scripts/**"
---
# Back-end Dicte

- Python 3.12, FastAPI, DuckDB (en mémoire, lecture seule après chargement), rapidfuzz, pydantic, pydantic-settings,
  `openai` (client compatible pour l'API Meta), slowapi. Pas d'ORM, pas de base externe.
- Arborescence : `backend/app/{main,config,donnees,comprendre,retrouver,llm,validation,mesure,limites}.py` et
  `backend/app/decisions/{facture,garantie,piece,fluides,vente,message}.py` (voir `specs/00-socle-deploiement/design.md`).
- Les fonctions de décision sont **pures** : `(bon, resolution, jour) -> Decision`, sans accès réseau, testables sans base.
- Montants en **centimes entiers** ; heures en `fractions.Fraction` ; jamais de `float` pour l'argent.
- Toute réponse suit `specs/CONTRAT-API.md` (modèles Pydantic du même nom).
- Une décision qui plante devient une décision `a_valider` « erreur de calcul » ; les autres continuent.
- Date du jour applicative : `DICTE_AUJOURDHUI` (défaut `2026-12-01`), jamais `date.today()` dans la logique métier.
- Lecture CSV : Paris `header=true, all_varchar=true` ; Lyon en plus `delim=';'`. Nombres FR `1 140,00`, dates `jj/mm/aa`.
- Tests : `pytest -q` ; chaque spec a ses propriétés (section « Propriétés » du design) → un test chacune.
