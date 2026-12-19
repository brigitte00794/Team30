# Tâches — 00 Socle et mise en ligne
Rôles : **S** Stéphane, **B** Brigitte. Priorité : **P1** indispensable, **P2** solidité, **P3** bonus.

- [x] 1.1 FastAPI minimal : `/api/health`, montage du front construit, repli `index.html`
  - Test : `backend/tests/test_health.py`
  - _Exigences : SOC-1.1, SOC-1.4_
  - 15 min · S · P1
- [ ] 1.2 `Dockerfile` deux étapes + déploiement Railway (ou Render) branché sur `main` ; URL testée en navigation privée
  - _Exigences : SOC-1.2, SOC-1.3, SOC-3.2_
  - 25 min · S · P1 · **avant 11 h 45**
- [ ] 1.3 Squelette Vite + React + Tailwind dans `frontend/` qui affiche « Dicte » et l'état de `/api/health`
  - _Exigences : SOC-1.1_
  - 15 min · B · P1
- [x] 2.1 Configuration (`MODEL_API_KEY` en variable d'hébergeur), `.env.example` sans valeur
  - _Exigences : SOC-2.1_
  - 5 min · S · P1
- [ ] 2.2 Limite de débit sur `/api/bons` et plafond de dépense, bascule en mode règles
  - Test : 21 appels en une minute → 429 ; clé absente → `mode_modele: "regles"`
  - _Exigences : SOC-2.2, SOC-2.3_
  - 20 min · S · P2
- [ ] 3.1 Chargement des données en tâche de fond au démarrage, `donnees_chargees` dans `/api/health`
  - _Exigences : SOC-3.1_
  - 10 min · S · P1
