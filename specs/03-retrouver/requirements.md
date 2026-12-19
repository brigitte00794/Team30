# Exigences — 03 Retrouver client, machine, pièce, contrat

**Pourquoi :** « Le Comptoir » peut être trois clients, « la plonge » une machine sans identifiant à Lyon. L'agent retrouve
les bons objets et dit à quel point il en est sûr.
**Enjeu :** une facture adressée au mauvais client est pire qu'une facture oubliée.

## Exigence RES-1 — Partir du planning
1. **RES-1.1** QUAND le bon est lié à une visite planifiée (`planif_id`), LE SYSTÈME DOIT prendre son client et sa machine avec une confiance de 1,0.
2. **RES-1.2** SINON, LE SYSTÈME DOIT chercher d'abord parmi les visites du technicien ce jour-là, puis parmi les clients de son agence, puis parmi tous les clients.

## Exigence RES-2 — Rapprochement avec confiance
1. **RES-2.1** LE SYSTÈME DOIT rapprocher la mention du client par similarité de texte (nom, enseigne, ville) et renvoyer les 3 meilleurs candidats avec un score de 0 à 1.
2. **RES-2.2** LE SYSTÈME DOIT rapprocher la machine parmi le parc du client (type, marque, modèle, localisation) ; à Lyon, accepter une description libre.
3. **RES-2.3** LE SYSTÈME DOIT rapprocher chaque pièce du catalogue par famille et marque de la machine, et renvoyer la référence, le prix d'achat et le prix de vente.
4. **RES-2.4** LE SYSTÈME DOIT trouver le contrat actif de la machine ou du client à la date du bon (spec 01).
5. **RES-2.5** SI le meilleur score est inférieur à 0,85 ou si l'écart avec le deuxième est inférieur à 0,1, ALORS LE SYSTÈME DOIT déclencher une question (spec 02) au lieu de choisir.

## Exigence RES-3 — Traçabilité
1. **RES-3.1** LE SYSTÈME DOIT joindre à chaque objet retrouvé ses preuves (fichier, clé, valeur) pour l'affichage « pourquoi ».
