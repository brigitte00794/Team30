---
name: dicte-regles-metier
description: Calculer une facture, une garantie ou un contrôle de fluides Brévane avec les règles codées de Dicte (grille 2026, contrats Essentiel/Confort/Premium, garanties fabricants, PRG). À utiliser pour écrire ou tester les specs 04, 05, 07 et 11.
---

# Règles métier de Dicte

Les chiffres exacts sont dans `.github/instructions/regles-brevane.instructions.md` ; les textes à citer dans
`data/context-en/documents/` (conditions_contrats_2026, grille_tarifaire_2026, garanties_fabricants, memo_fluides_frigorigenes_2026).

## Facture d'un bon, pas à pas
1. Agence (Gennevilliers / Vénissieux) → tarifs.
2. Contrat actif de la machine (Paris : `parc.contrat_id`) ou du client (Lyon) à la date → formule ou `None`.
3. Type : dépannage, retour, contrôle d'étanchéité, préventive, visite de devis, client absent.
4. Lignes : déplacement, main-d'œuvre (`max(1 h, demi-heures entamées)`), pièces (prix de vente), forfait ; chacune
   « facturée » ou « offerte » selon la formule, avec sa clause.
5. Issue : `valide` si tout est retrouvé (confiance ≥ 0,85), durée connue, total < 1 500 € ; `bloque` au-delà de six
   semaines ; sinon `a_valider` avec ce qui manque.

## Exemples à recalculer à la main dans les tests
| Cas | Calcul | Total HT |
|---|---|---|
| Lyon, hors contrat, dépannage 80 min, pièce 214,30 € (fictive) | 69 + 1,5 × 86 + 214,30 | 412,30 € |
| Même bon, client Confort | 0 + 0 + 214,30 | 214,30 € |
| Même bon, client Premium | 0 + 0 + 0 | 0 € |
| Paris, hors contrat, dépannage 20 min, sans pièce | 79 + 1 × 92 | 171,00 € |
| Lyon, retour, hors contrat, 40 min | 0 + 1 × 86 | 86,00 € |
| Lyon, retour, Essentiel, 40 min | 0 + 0 | 0 € |
| Paris, contrôle d'étanchéité, hors contrat | 145 | 145,00 € |

## Garantie
Même marque que la machine · non consommable · âge machine < 24 mois (Polarys, Glacéo, Vulcane) ou < 12 mois (autres)
· réclamation sous 60 jours · montant = prix d'achat + 65 €.

## Fluides
12,34 kg de R404A = 48,4 t éq. CO₂ → tous les 12 mois ; 13 kg = 51,0 t → tous les 6 mois ; R290 → non soumis.
