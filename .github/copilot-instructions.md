# Instructions Copilot — Dicte (Kaoly Hackathon, 19 décembre 2026)

Tu codes **Dicte** avec Stéphane (back) et Brigitte (front), dans le fork du dépôt officiel du hackathon. Le technicien de
Brévane dicte son bon ; l'agent retrouve client, machine, pièce et contrat, puis décide : facturer ou offrir, réclamer la
garantie, pièce et retour, contrôle des fluides, contrat, devis, message au client.

## Avant d'écrire du code
1. Lis `specs/README.md` (index, jalons, ordre de coupe) et `specs/CONTRAT-API.md` (formes partagées front / back).
2. Lis la spec de la tâche : `specs/NN-sujet/requirements.md`, `design.md`, `tasks.md`.
3. Lis aussi `AGENTS.md` et `data/SCHEMA.json` du dépôt officiel, et `examples/load_data.py` (formats lyonnais).

## Règle d'or
**L'IA comprend, le code calcule, l'humain tranche les cas douteux.** Aucun montant, aucune issue, aucune date ne vient du
modèle. Chaque ligne de facture et chaque décision citent leur clause (document + texte exact).

## Méthode pour chaque tâche
Test d'abord (`backend/tests/` ou `*.test.tsx`) → code minimal → tests verts → coche `- [x]` dans `tasks.md` → commit
`feat(NN): n.m titre` → push sur `main` (Railway / Render redéploie). Une tâche à la fois, dans l'ordre de priorité P1, P2, P3.

## Règles du hackathon (disqualification sinon)
- L'application doit tourner **en ligne** ; jamais d'URL `localhost` écrite dans le code (le script officiel la détecte).
- **Aucun résultat en dur** présenté comme un calcul : chaque chiffre affiché vient d'une requête sur `data/`.
- **Aucun code écrit avant samedi 10 h** : on ne copie rien d'un ancien projet ; on peut utiliser des bibliothèques open source publiques et les créditer.
- **Ne jamais contacter** une personne, un numéro ou une adresse de la base (données fictives) : aucun envoi de SMS, courriel ou WhatsApp.
- Les deux coéquipiers doivent comprendre le code : écris simple, nomme clairement, commente le pourquoi.

## Interdits techniques
Secrets dans le dépôt (`MODEL_API_KEY` uniquement en variable d'environnement de l'hébergeur) ; écrire dans `data/` ;
montants en flottant (centimes entiers) ; `eval`, `shell=True` ; `dangerouslySetInnerHTML` ; polices ou scripts par CDN.

## Langue
Interface 100 % en français simple. Noms de domaine en français dans le code (`bon`, `decision`, `clause`, `preuve`).
