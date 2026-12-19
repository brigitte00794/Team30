---
mode: 'agent'
description: 'Vérification finale avant le dépôt BuilderBase (16 h 45)'
---
Vérifie que Dicte est prêt à être soumis.

1. Lance `python3 scripts/check_submission.py --url ${input:url:https://…}` et corrige chaque problème signalé.
2. Cherche dans `frontend/src` et `backend/` toute URL `localhost` ou `127.0.0.1` écrite en dur, tout chiffre de la
   direction écrit en dur, toute clé ou valeur secrète.
3. Ouvre l'URL avec le serveur MCP Playwright en 390 × 844 : accueil → Technicien → un exemple → cartes ; puis `/bureau`
   et `/direction`. Fais une capture de chaque écran dans `docs/captures/`.
4. Vérifie que le README contient en tête : équipe, membres, URL, lien de démo, schéma Mermaid ; et que tous les liens s'ouvrent.
5. Donne-moi la liste des 5 éléments à coller sur BuilderBase.
