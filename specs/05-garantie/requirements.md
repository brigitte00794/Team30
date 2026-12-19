# Exigences — 05 Décision 2 : réclamer la garantie fabricant

**Pourquoi :** l'acheteuse : « J'ai l'impression qu'on en rate la moitié. » Personne n'est chargé de repérer les pièces sous
garantie ; la réclamation doit partir sous 60 jours. Premier passage : à Paris seul, environ 190 pièces de marque posées
sur des machines encore sous garantie, pour 84 réclamations déposées en deux ans.
**Enjeu :** de l'argent récupéré auprès des fabricants, sans rien demander au client.

## Exigence GAR-1 — Éligibilité par règles
1. **GAR-1.1** LE SYSTÈME DOIT déclarer une pièce éligible QUAND la pièce est de la même marque que la machine, n'est pas un consommable, et que la machine a été mise en service depuis moins de 24 mois (Polarys, Glacéo, Vulcane) ou 12 mois (Frigonord, Thermaline, Inoxa, Kalda) à la date du bon.
2. **GAR-1.2** LE SYSTÈME DOIT exclure les consommables : fluide, filtres, joints, sondes, thermostats universels, contacteurs, condensateurs (familles `FLUID`, `FILTR`, `JOINT`, `SONDE`, `THERM`, `CONTA`, `CONDO` et références `-UNI-`).
3. **GAR-1.3** LE SYSTÈME DOIT calculer le montant réclamable : prix d'achat de la pièce + forfait main-d'œuvre de 65 € HT.
4. **GAR-1.4** LE SYSTÈME DOIT vérifier qu'aucune réclamation n'existe déjà pour cette intervention et cette pièce (`garanties_constructeur.csv`).

## Exigence GAR-2 — Préparer la réclamation
1. **GAR-2.1** LE SYSTÈME DOIT préparer le brouillon selon le fabricant : portail (Polarys, Inoxa), formulaire PDF par courriel avec photo de la plaque (Glacéo, Kalda), formulaire avec retour de la pièce (Vulcane), courriel au distributeur avec numéro de série (Frigonord, Thermaline).
2. **GAR-2.2** LE SYSTÈME DOIT afficher la date limite (date du bon + 60 jours) et passer en `a_valider` si la photo de plaque ou le numéro de série manque.
3. **GAR-2.3** LE SYSTÈME DOIT signaler que les identifiants du portail Inoxa ne sont plus connus (ils étaient détenus par une salariée partie en 2024).
4. **GAR-2.4** LE SYSTÈME DOIT rendre `bloque` une réclamation dont la date limite est dépassée, avec la clause des 60 jours.
