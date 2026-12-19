---
name: dicte-comprendre-bon
description: Transformer un bon dicté par un technicien frigoriste (français oral, jargon) en bon structuré avec citations, via Muse Spark ou l'analyseur par règles de secours, et décider quand reposer une question. À utiliser pour les specs 02 et 03.
---

# Comprendre un bon dicté

## Ce que dit un technicien (exemples réels du style des « Observations » lyonnaises)
- « Dégivrage manuel + réglage régulateur, fonctionne. Surveiller. »
- « Condensateur de démarrage HS, réf CONDO-UNI-135 pas dans le véhicule. Pièce à commander, revisite à planifier. »
- « Recharge fluide frigorigène, remplacé FLUID-UNI-100. Essais OK. »
- À l'oral : « j'ai changé la pompe sur la Glacéo, une heure vingt sur place, il me manquait le joint, je repasse jeudi ».

## Sortie attendue
`{client_mention, machine_mention, travaux, pieces:[{mention, quantite}], duree_sur_site_min, resultat, retour_prevu,
fluide, charge_kg, citations:[{champ, extrait}]}` ; `resultat` ∈ resolu · piece_a_commander · non_resolu · devis_a_faire.

## Lexique utile
plonge / lave-vaisselle à capot · CF = chambre froide (positive / négative) · vitrine · armoire · machine à glaçons ·
compresso = compresseur · détendeur · électrovanne · évapo / VEVAP = ventilateur d'évaporateur · VCOND = ventilateur de
condenseur · régul = régulateur · « HS » = hors service · « revisite » = retour.

## Relancer plutôt que deviner
- Client ou machine ambigus (score < 0,85 ou écart < 0,1) → une question, trois choix cliquables.
- Machine soumise aux fluides sans charge connue → « Tu peux me lire la charge et le fluide sur la plaque ? »
- Au plus deux questions ; ensuite, décisions « à valider ».

## Vérifier
Chaque citation doit apparaître mot à mot dans le texte (sinon le champ est vidé). Tester avec 10 bons dont 5 tirés de
`interventions_lyon.csv` (colonnes `Matériel`, `Panne signalée`, `Observations`, `Durée`).
