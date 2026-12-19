# Exigences — 11 Mesure : la fuite, le rattrapage, le lot de contrôle

**Pourquoi :** la présidente veut savoir « où on perd de l'argent, avec un chiffre, et quoi faire lundi ». Le jury veut la
preuve que le système tourne vraiment sur les données de Brévane.
**Enjeu :** 30 points de valeur + la vérification « real execution ». Tous les chiffres de la démo sortent d'ici.

## Exigence MES-1 — La fuite chiffrée
1. **MES-1.1** LE SYSTÈME DOIT calculer, par agence, type et formule de contrat, les interventions terminées sans facture liée, entre le début des données et six semaines avant le jour de l'application.
2. **MES-1.2** LE SYSTÈME DOIT valoriser ces interventions en appliquant la spec 04 (et non une moyenne), en excluant ce que le contrat couvre, et donner le total en euros HT.
3. **MES-1.3** LE SYSTÈME DOIT compter les factures émises à tort (client sous contrat facturé pour un élément couvert) et leur montant.
4. **MES-1.4** LE SYSTÈME DOIT fournir le détail cliquable de chaque chiffre (`/api/direction/{indicateur}/details`).

## Exigence MES-2 — À facturer lundi
1. **MES-2.1** LE SYSTÈME DOIT lister les interventions terminées non facturées de moins de six semaines (encore facturables), avec la facture calculée par la spec 04.
2. **MES-2.2** LE SYSTÈME DOIT lister les pièces posées encore réclamables en garantie (moins de 60 jours), par la spec 05.

## Exigence MES-3 — Le lot de contrôle
1. **MES-3.1** LE SYSTÈME DOIT tirer (graine fixe) 50 bons lyonnais historiques hors contrat **facturés**, et rejouer leur texte (`Matériel`, `Panne signalée`, `Observations`, `Durée`) dans le flux complet 02 → 04.
2. **MES-3.2** LE SYSTÈME DOIT comparer le montant décidé au montant réellement facturé : part exacte à 1 € près, écart médian, et la liste des écarts.
3. **MES-3.3** LE SYSTÈME DOIT calculer ce lot à la demande ou au démarrage, en mode règles s'il n'y a pas de modèle, et indiquer le mode utilisé.
4. **MES-3.4** LE SYSTÈME DOIT fournir 5 bons historiques réels comme exemples de démo (`/api/exemples`).
