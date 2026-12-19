---
mode: 'agent'
description: 'Implémenter une tâche des specs Dicte (test d abord, code, cocher, commit)'
---
Implémente la tâche **${input:tache:ex. 04-facturer 1.2}** de Dicte.

1. Lis `specs/README.md`, `specs/CONTRAT-API.md`, puis `specs/<dossier>/requirements.md`, `design.md` et `tasks.md`.
2. Liste les critères (`_Exigences : …_`) de la tâche et les propriétés du design qui s'y rapportent.
3. Écris d'abord le ou les tests, lance-les et montre qu'ils échouent.
4. Écris le code le plus simple qui les fait passer, aux emplacements indiqués par le design.
5. Lance tous les tests concernés ; corrige jusqu'au vert.
6. Coche la tâche dans `tasks.md`, puis propose le message de commit `feat(<NN>): <n.m> <titre>`.
7. Résume en 5 lignes ce qui a été fait et ce qu'il faut savoir pour l'expliquer au jury.

Arrête-toi et demande-moi si : un test échoue deux fois, la spec te paraît contredire les documents de `data/`, ou tu dois
toucher à `data/`, aux secrets ou à un autre dossier de spec.
