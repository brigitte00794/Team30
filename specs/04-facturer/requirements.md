# Exigences — 04 Décision 1 : facturer ou offrir

**Pourquoi :** à Lyon, environ 3 dépannages hors contrat sur 10 ne sont jamais facturés, et des clients Premium sont
facturés à tort (premier passage sur les données, à recalculer par la spec 11). La présidente : « Je suis sûre qu'on
facture tout ce qu'on fait. »
**Enjeu :** 30 points de valeur business. Chaque ligne cite sa clause ; aucun montant ne vient du modèle.

## Exigence FAC-1 — Calcul par règles codées
1. **FAC-1.1** LE SYSTÈME DOIT calculer la facture d'un bon uniquement à partir de la grille tarifaire 2026, des conditions des contrats 2026 et du catalogue (prix de vente).
2. **FAC-1.2** LE SYSTÈME DOIT appliquer le déplacement forfaitaire (Gennevilliers 79 €, Vénissieux 69 € HT) aux seuls clients hors contrat, et jamais sur un retour.
3. **FAC-1.3** LE SYSTÈME DOIT facturer la main-d'œuvre (Gennevilliers 92 €, Vénissieux 86 € HT de l'heure) par demi-heure entamée avec une heure minimum, aux clients hors contrat et Essentiel ; l'offrir aux Confort et Premium ; sur un retour, ne la facturer qu'aux clients hors contrat.
4. **FAC-1.4** LE SYSTÈME DOIT facturer les pièces au prix de vente du catalogue aux clients hors contrat, Essentiel et Confort, et les offrir aux Premium.
5. **FAC-1.5** LE SYSTÈME DOIT facturer le contrôle d'étanchéité (Gennevilliers 145 €, Vénissieux 135 € HT) aux seuls clients hors contrat, et ne rien facturer pour une visite de devis ni une visite préventive.
6. **FAC-1.6** QUAND le client est absent, LE SYSTÈME DOIT facturer le seul déplacement aux clients hors contrat, et rien aux clients sous contrat.
7. **FAC-1.7** LE SYSTÈME DOIT produire une ligne par élément, offerte ou facturée, avec la clause qui la justifie, et un motif en une phrase.

## Exigence FAC-2 — Trois issues
1. **FAC-2.1** LE SYSTÈME DOIT rendre `valide` quand client, machine, contrat et pièces sont retrouvés avec confiance ≥ 0,85, la durée est connue et le total est inférieur à 1 500 € HT.
2. **FAC-2.2** LE SYSTÈME DOIT rendre `a_valider` dans tous les autres cas, en disant ce qui manque.
3. **FAC-2.3** LE SYSTÈME DOIT rendre `bloque` pour un bon vieux de plus de six semaines (« un rapport non facturé six semaines après l'intervention n'est jamais facturé »), avec la clause citée.
4. **FAC-2.4** LE SYSTÈME DOIT signaler quand un client sous contrat Premium ou Confort aurait été facturé selon l'ancienne pratique (litige évité), pour l'écran de la direction.
