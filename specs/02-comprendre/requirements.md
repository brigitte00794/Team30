# Exigences — 02 Comprendre le bon dicté

**Pourquoi :** le technicien parle comme au téléphone. L'agent doit en tirer un bon structuré, et prouver chaque champ par
les mots exacts du technicien. Il comprend ; il ne calcule rien.
**Enjeu :** le déclic de la démo et la promesse « zéro saisie » pour un technicien de 45 ans qui n'aime pas les ordinateurs.

## Exigence CMP-1 — Du texte au bon
1. **CMP-1.1** QUAND un texte arrive sur `POST /api/bons`, LE SYSTÈME DOIT produire un `Bon` (CONTRAT-API) : mentions du client, de la machine et des pièces, durée sur place, résultat, retour prévu, charge de fluide lue s'il y en a une.
2. **CMP-1.2** LE SYSTÈME DOIT associer à chaque champ rempli une citation mot à mot du texte ; un champ sans citation reste vide.
3. **CMP-1.3** LE SYSTÈME DOIT comprendre le français oral et le jargon du métier (« compresso », « la plonge », « 1 h 20 », « une heure vingt », « il me manquait le joint »).
4. **CMP-1.4** LE SYSTÈME DOIT utiliser le modèle Meta (Muse Spark, compatible OpenAI) avec une sortie JSON validée par schéma, et retomber sur un analyseur par règles (expressions régulières et mots-clés) si le modèle est indisponible.
5. **CMP-1.5** LE SYSTÈME DOIT ne jamais demander au modèle un prix, un montant ou une décision.

## Exigence CMP-2 — Relancer plutôt que deviner
1. **CMP-2.1** QUAND le client, la machine ou la pièce restent ambigus après la recherche (spec 03), LE SYSTÈME DOIT poser **une** question avec au plus 3 choix cliquables (« C'est laquelle ? Pizzeria Fratelli · Le Saigon Bis · autre »).
2. **CMP-2.2** QUAND une machine soumise aux fluides n'a pas de charge connue, LE SYSTÈME DOIT demander au technicien de lire la plaque (« Tu peux me dire la charge et le fluide sur la plaque ? »).
3. **CMP-2.3** QUAND le technicien répond (`POST /api/bons/{id}/reponses`), LE SYSTÈME DOIT compléter le bon et recalculer les décisions.
4. **CMP-2.4** LE SYSTÈME DOIT poser au plus 2 questions par bon ; au-delà, les décisions partent « à valider ».
