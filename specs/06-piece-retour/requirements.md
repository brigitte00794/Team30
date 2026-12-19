# Exigences — 06 Décision 3 : la pièce et le retour

**Pourquoi :** le kit des camions date de 2019 ; un dépannage sur quatre finit en « pièce à commander » ; le planificateur
« ne sait jamais quand la pièce arrive ». Premier passage : 43 des 190 visites de la semaine attendent une pièce.
**Enjeu :** moins de retours gratuits (le déplacement d'un retour n'est jamais refacturé) et un client prévenu.

## Exigence PIE-1 — Trouver la pièce
1. **PIE-1.1** QUAND le résultat est `piece_a_commander` ou qu'une pièce est dite manquante, LE SYSTÈME DOIT chercher la pièce, dans l'ordre, dans le camion du technicien (`stock_vehicules`), dans le magasin de son agence (`stock_magasins`), puis dans l'autre magasin.
2. **PIE-1.2** LE SYSTÈME DOIT proposer l'action : « dans ton camion », « à prendre au magasin de Gennevilliers / Vénissieux », ou « à commander » (stock nul ou sous le seuil de réapprovisionnement).
3. **PIE-1.3** LE SYSTÈME DOIT signaler quand la pièce ne fait pas partie du kit 2019 du camion (`quantite_cible_kit = 0`) mais qu'elle a été utilisée au moins 3 fois par ce technicien sur 12 mois : suggestion d'ajout au kit.

## Exigence PIE-2 — Le retour
1. **PIE-2.1** LE SYSTÈME DOIT préparer un retour à planifier (client, machine, pièce attendue, priorité reprise du bon), au format des visites planifiées.
2. **PIE-2.2** LE SYSTÈME DOIT préciser sur le retour que le déplacement ne sera pas refacturé, avec la clause.
3. **PIE-2.3** LE SYSTÈME DOIT rendre `valide` quand la pièce est en stock, `a_valider` quand elle est à commander (un humain passe la commande).
