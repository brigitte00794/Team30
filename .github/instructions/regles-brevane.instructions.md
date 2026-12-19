---
applyTo: "backend/app/decisions/**,backend/app/mesure.py,backend/tests/**"
---
# Règles métier de Brévane (sources : `data/context-en/documents/`)

## Grille 2026 hors contrat (`grille_tarifaire_2026.md`), HT
| | Gennevilliers (IDF) | Vénissieux (Lyon) |
|---|---|---|
| Déplacement (forfait) | 79 € | 69 € |
| Main-d'œuvre, de l'heure | 92 € | 86 € |
| Contrôle d'étanchéité (forfait) | 145 € | 135 € |
| Visite avant devis | gratuite | gratuite |
Main-d'œuvre par demi-heure entamée, **une heure minimum**. Pièces au prix de vente du catalogue. Majoration samedi /
astreinte +50 % non suivie dans les exports (ne pas l'appliquer).

## Contrats 2026 (`conditions_contrats_2026.md`)
| | Essentiel | Confort | Premium |
|---|---|---|---|
| Prix annuel HT | 480 € + 60 €/machine | 890 € + 110 €/machine | 1 450 € + 190 €/machine |
| Dépannage : déplacement | inclus | inclus | inclus |
| Dépannage : main-d'œuvre | facturée | incluse | incluse |
| Dépannage : pièces | facturées | facturées | incluses |
| Contrôle d'étanchéité | inclus | inclus | inclus |
- Retour : le déplacement n'est **jamais** refacturé ; la main-d'œuvre du retour n'est facturée qu'aux clients hors contrat ;
  les pièces du retour selon la formule.
- Client absent : hors contrat → déplacement facturé ; sous contrat → rien.
- **Un rapport non facturé six semaines après l'intervention n'est jamais facturé.**
- Le contrat couvre les machines liées dans le parc (`parc_equipements.contrat_id`).

## Garanties fabricants (`garanties_fabricants.md`)
24 mois après mise en service : Polarys, Glacéo, Vulcane ; 12 mois : Frigonord, Thermaline, Inoxa, Kalda.
Réclamation **sous 60 jours** après le remplacement ; remboursement = prix d'achat de la pièce + 65 € HT.
Exclus : fluide, filtres, joints, sondes, thermostats universels, contacteurs, condensateurs.

## Fluides (`memo_fluides_frigorigenes_2026.md`)
t éq. CO₂ = charge (kg) × PRG ÷ 1 000 ; PRG : R404A 3 922, R134a 1 430, R452A 2 140, R449A 1 397, R290 3, R744 1.
≥ 5 t → contrôle tous les 12 mois ; ≥ 50 t → tous les 6 mois. Inclus pour les clients sous contrat ; vente au forfait sinon.

Chaque décision cite la ou les phrases exactes (version anglaise de `context-en/documents/` ou française de `documents/`).
