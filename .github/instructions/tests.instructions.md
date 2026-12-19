---
applyTo: "backend/tests/**,frontend/src/**/*.test.ts,frontend/src/**/*.test.tsx"
---
# Tests

- Chaque « Propriété » d'un `design.md` = un test nommé `test_<spec>_p<n>_<idee>`.
- Les montants attendus sont recalculés à la main dans le test, à partir de la grille et des contrats (jamais copiés d'une sortie du code).
- Ne modifie jamais un test pour le faire passer si la règle métier dit le contraire : signale l'écart dans la tâche.
- Back : `pytest -q`, sans réseau (le client modèle est remplacé par l'analyseur par règles ou un faux client).
- Front : Vitest + Testing Library pour les composants ; Playwright (MCP) pour vérifier l'URL en ligne en 390 × 844.
