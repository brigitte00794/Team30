# Exigences — 12 Écran du technicien (mobile)

**Pourquoi :** « Imaginez un technicien français qui ne parle pas anglais et utilise à peine un ordinateur, au volant d'un
camion. » La présidente : « Mes techniciens ont 45 ans en moyenne et un téléphone. »
**Enjeu :** le déclic du jury en moins de 60 secondes, et le critère « UX pour le vrai utilisateur ».

## Exigence TEC-1 — Partir de sa journée
1. **TEC-1.1** LE SYSTÈME DOIT afficher, sur un téléphone (largeur 360–430 px), le choix du technicien puis ses visites du jour (créneau, client, machine, statut) depuis `/api/techniciens/{id}/visites`.
2. **TEC-1.2** QUAND le technicien touche une visite, LE SYSTÈME DOIT ouvrir le bon de cette visite (le `planif_id` est envoyé avec le texte).
3. **TEC-1.3** LE SYSTÈME DOIT proposer aussi « Autre intervention » pour un bon hors planning.

## Exigence TEC-2 — Dicter
1. **TEC-2.1** LE SYSTÈME DOIT offrir un gros bouton micro (au moins 72 px) qui utilise la reconnaissance vocale du navigateur en `fr-FR`, avec le texte qui s'écrit en direct.
2. **TEC-2.2** LE SYSTÈME DOIT offrir un champ texte de secours et des exemples de bons à toucher (`/api/exemples`) pour les jurés sans micro.
3. **TEC-2.3** LE SYSTÈME DOIT n'afficher que du français, sans jargon informatique.

## Exigence TEC-3 — Voir les décisions arriver
1. **TEC-3.1** QUAND la réponse arrive, LE SYSTÈME DOIT afficher une carte par décision, une à une (cascade de 120 ms), avec icône, titre, montant, issue (« Fait », « À valider », « Bloqué ») et une ligne « pourquoi ».
2. **TEC-3.2** QUAND l'agent pose une question, LE SYSTÈME DOIT l'afficher comme un message avec des boutons de réponse, et relancer le calcul au toucher.
3. **TEC-3.3** LE SYSTÈME DOIT montrer les citations : les mots du technicien qui ont servi sont surlignés dans son texte.
4. **TEC-3.4** LE SYSTÈME DOIT rester utilisable d'une main : boutons en bas de l'écran, cibles d'au moins 48 px, contraste AA.
