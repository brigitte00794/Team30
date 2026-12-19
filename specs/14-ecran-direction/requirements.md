# Exigences — 14 Écran de la direction

**Pourquoi :** au CODIR du 19 novembre, la présidente veut savoir avant la fin de l'année : où l'entreprise perd de
l'argent (chiffré), ce qui peut changer dès janvier sans recruter, et si l'IA peut absorber la charge du service client et
de l'administration des ventes. Le plan de sauvegarde exige environ 1 M€ de résultat en plus par an.
**Enjeu :** l'écran de la fin de démo : « avant / après » en euros, chaque chiffre cliquable.

## Exigence DIR-1 — Trois réponses à la présidente
1. **DIR-1.1** LE SYSTÈME DOIT afficher « Où on perd de l'argent » : fuite de facturation par agence (spec 11), factures émises à tort, garanties non réclamées.
2. **DIR-1.2** LE SYSTÈME DOIT afficher « Ce qu'on change lundi » : montant à facturer encore dans les délais, réclamations encore possibles, contrôles de fluides à proposer.
3. **DIR-1.3** LE SYSTÈME DOIT afficher « Ce que l'IA absorbe » : part des décisions traitées seules, bons traités, questions posées, charges de fluides complétées par le terrain.
4. **DIR-1.4** LE SYSTÈME DOIT afficher le lot de contrôle : « sur 50 bons lyonnais réels, Dicte retrouve le montant facturé à 1 € près dans X % des cas », avec le mode (modèle ou règles).

## Exigence DIR-2 — Preuve au clic
1. **DIR-2.1** QUAND un chiffre est cliqué, LE SYSTÈME DOIT ouvrir un tiroir avec les lignes sources (`/api/direction/{indicateur}/details`).
2. **DIR-2.2** LE SYSTÈME DOIT n'afficher aucun chiffre écrit en dur : tout vient de `/api/direction`.
3. **DIR-2.3** LE SYSTÈME DOIT indiquer « Premier passage sur les exports au 1er décembre 2026 » sous les totaux.
