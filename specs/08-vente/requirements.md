# Exigences — 08 Décisions 5 et 6 : proposer un contrat, préparer un devis

**Pourquoi :** le commercial : « Les clients qui ont trois pannes par an sans contrat, ce sont mes meilleurs prospects et je
ne les vois pas. » L'administration des ventes découvre des demandes de devis « sur un bout de papier », parfois une semaine
plus tard.
**Enjeu :** une nouvelle source de revenus, et des devis qui partent le jour même.

## Exigence VEN-1 — Proposer un contrat
1. **VEN-1.1** QUAND un client hors contrat compte au moins 3 dépannages dans les 12 mois précédant le bon (celui-ci compris), LE SYSTÈME DOIT produire une proposition de contrat.
2. **VEN-1.2** LE SYSTÈME DOIT comparer ce que le client a payé sur 12 mois (factures d'intervention) au prix catalogue de la formule Confort (890 € + 110 € par machine) et Essentiel (480 € + 60 € par machine), en citant les conditions 2026.
3. **VEN-1.3** LE SYSTÈME DOIT rendre la proposition `a_valider` : c'est le commercial qui l'envoie.

## Exigence VEN-2 — Préparer un devis
1. **VEN-2.1** QUAND le résultat est `devis_a_faire` ou que le technicien parle de remplacer la machine, LE SYSTÈME DOIT créer un brouillon de devis pour l'administration des ventes : machine actuelle, âge, pannes sur 24 mois, lignes « fourniture équivalente actuelle, pose, dépose de l'ancien » à chiffrer.
2. **VEN-2.2** LE SYSTÈME DOIT dater la demande au jour du bon, pour mesurer le délai d'envoi.
3. **VEN-2.3** LE SYSTÈME DOIT laisser les prix de fourniture vides : aucun montant inventé.
