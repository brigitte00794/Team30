# Exigences — 07 Décision 4 : contrôle d'étanchéité et charge manquante

**Pourquoi :** la responsable QHSE ne sait pas quelles machines lyonnaises sont soumises au contrôle, faute de charge
renseignée (premier passage : 1 854 machines sans charge à Vénissieux) ; les clients hors contrat ne se voient jamais
proposer le contrôle obligatoire.
**Enjeu :** conformité (contrôle de la DREAL possible) et une vente oubliée. La saisie terrain répare la donnée au passage.

## Exigence FLU-1 — Calcul réglementaire
1. **FLU-1.1** LE SYSTÈME DOIT calculer les tonnes équivalent CO₂ : charge (kg) × PRG ÷ 1 000, avec R404A 3 922, R134a 1 430, R452A 2 140, R449A 1 397, R290 3, R744 1.
2. **FLU-1.2** LE SYSTÈME DOIT exiger un contrôle tous les 12 mois à partir de 5 t éq. CO₂, tous les 6 mois à partir de 50 t.
3. **FLU-1.3** QUAND le dernier contrôle est plus ancien que la période exigée, LE SYSTÈME DOIT produire la décision : contrôle à planifier (client sous contrat, inclus) ou à proposer (hors contrat, au forfait de la grille).

## Exigence FLU-2 — Combler la donnée
1. **FLU-2.1** QUAND la charge ou le fluide de la machine est inconnu, LE SYSTÈME DOIT demander au technicien de les lire sur la plaque (question de la spec 02).
2. **FLU-2.2** QUAND le technicien répond, LE SYSTÈME DOIT enregistrer la valeur proposée pour le parc avec la source « lu sur la plaque par <technicien> le <date> », sans modifier les fichiers d'origine.
3. **FLU-2.3** LE SYSTÈME DOIT afficher sur l'écran de direction le nombre de charges complétées par le terrain.
