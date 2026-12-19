# Exigences — 13 Écran du bureau (assistante, ordinateur)

**Pourquoi :** la planificatrice de Lyon passe 3 h chaque vendredi à récupérer les bons en photo et 30 min par jour à
chercher si un client est sous contrat ; la chargée de recouvrement perd 30 min par litige « je suis sous contrat ».
**Enjeu :** elle ne voit plus que les cas douteux, et décide en un clic avec la preuve sous les yeux.

## Exigence BUR-1 — La file
1. **BUR-1.1** LE SYSTÈME DOIT afficher la file des décisions `en_attente` (`/api/file`), filtrable par type et agence, triée par montant.
2. **BUR-1.2** LE SYSTÈME DOIT afficher en tête le compteur « traitées seules aujourd'hui / à valider ».

## Exigence BUR-2 — Le détail
1. **BUR-2.1** QUAND une décision est sélectionnée, LE SYSTÈME DOIT afficher le texte du technicien avec citations surlignées, les objets retrouvés avec leurs preuves, les lignes (facturé / offert) et la clause de chaque ligne.
2. **BUR-2.2** LE SYSTÈME DOIT dire en une phrase pourquoi la décision attend (« contrat introuvable pour ce client à Lyon », « réclamation : photo de plaque manquante »).
3. **BUR-2.3** LE SYSTÈME DOIT offrir Approuver, Refuser (motif obligatoire) et Corriger (client, machine, pièce, durée), avec raccourcis clavier `A`, `R`, `C`, `J`/`K`.
4. **BUR-2.4** QUAND une correction est envoyée, LE SYSTÈME DOIT afficher les décisions recalculées et l'écart avec la version précédente.

## Exigence BUR-3 — Sortir
1. **BUR-3.1** LE SYSTÈME DOIT offrir le téléchargement de l'export CSV des factures.
2. **BUR-3.2** LE SYSTÈME DOIT afficher les brouillons (réclamation, devis, message) avec un bouton Copier et la mention « non envoyé ».
