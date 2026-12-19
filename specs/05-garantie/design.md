# Design — 05 Garantie

`backend/app/decisions/garantie.py`

```python
DUREE_MOIS = {"Polarys": 24, "Glacéo": 24, "Vulcane": 24, "Frigonord": 12, "Thermaline": 12, "Inoxa": 12, "Kalda": 12}
CONSOMMABLES = {"FLUID", "FILTR", "JOINT", "SONDE", "THERM", "CONTA", "CONDO"}
FORFAIT_MO_CENTS = 6500
CANAL = {"Polarys": "portail (5 min)", "Inoxa": "portail distributeur (identifiants perdus)",
         "Glacéo": "PDF par courriel + photo de la plaque", "Kalda": "PDF par courriel",
         "Vulcane": "PDF par courriel + retour de la pièce",
         "Frigonord": "courriel au distributeur + numéro de série", "Thermaline": "courriel au distributeur + numéro de série"}

def decider_garantie(bon: Bon, res: Resolution, jour: date) -> list[Decision]: ...   # une décision par pièce éligible
```
Âge de la machine : `jour − parc.date_mise_en_service` ; mois calculés avec `dateutil.relativedelta`.
Brouillon : objet, fabricant, modèle, numéro de série (`parc.numero_serie`), référence pièce, date de remplacement,
montant réclamé, pièces jointes à fournir. Source : `garanties_fabricants.md` (citer le tableau et la règle des 60 jours).

## Propriétés
- **P1** : une pièce `-UNI-` ou d'une famille consommable n'est jamais éligible.
- **P2** : machine Glacéo mise en service il y a 23 mois → éligible ; 25 mois → non.
- **P3** : montant = prix d'achat + 65 € exactement (centimes).
