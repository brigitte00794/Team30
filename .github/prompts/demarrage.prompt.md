---
mode: 'agent'
description: 'Premier lancement : lire le contexte, créer le squelette et le mettre en ligne'
---
On construit **Dicte** pour le Kaoly Hackathon. Rôle : **${input:role:back (Stéphane) ou front (Brigitte)}**.

1. Lis `AGENTS.md`, `data/SCHEMA.json`, `.agents/skills/brevane-domain-primer/SKILL.md`, `.agents/skills/cloud-deploy-fast/SKILL.md`,
   puis `specs/README.md` et `specs/CONTRAT-API.md`. Ne lis les autres specs que quand tu en as besoin.
2. Résume-moi en 8 lignes : le produit, mon périmètre, mes tâches P1 dans l'ordre, et ce que je dois recevoir de mon binôme.
3. Back : réalise `specs/00-socle-deploiement` tâches 1.1, 1.2, 2.1, 3.1 (FastAPI, Dockerfile, déploiement, santé).
   Front : réalise `specs/00-socle-deploiement` tâche 1.3, puis `specs/15-design-motion` 1.1, puis `specs/12-ecran-technicien` 1.1 avec les maquettes.
4. Vérifie que l'URL en ligne répond (`/api/health`) en navigation privée avant de continuer.
