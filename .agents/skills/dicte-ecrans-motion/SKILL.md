---
name: dicte-ecrans-motion
description: Construire les trois écrans de Dicte (technicien mobile, bureau, direction) avec les jetons de design, les cartes de décision animées en cascade, le micro fr-FR et les compteurs. À utiliser pour les specs 12 à 15.
---

# Écrans et animations de Dicte

## Principes
- Un écran, une idée, un gros chiffre. Le technicien a un téléphone et peu de temps ; l'assistante veut décider en 10 s ;
  la présidente veut trois réponses à trois questions.
- Références : WhatsApp (conversation et vocal), Linear (boîte de réception, raccourcis), Ramp (validation), Stripe (chiffres).
- Identité proche de Kaoly : papier crème, encre, rouge d'accent, titres à empattements (Instrument Serif), texte Inter.

## Carte de décision (composant central)
```
┌─────────────────────────────────────────┐
│ [icône]  Facture             412,30 €   │  titre + montant (chiffres tabulaires)
│ ✓ Fait   ·  Hors contrat, 1 h 30 facturée│  issue (couleur + icône + libellé) + motif
│ Pourquoi ▸ « Labor billed per half-hour…»│  clause dépliable
└─────────────────────────────────────────┘
```
Ordre d'affichage : facture, garantie, pièce, fluides, contrat, devis, message. Cascade de 120 ms (spring 420 / 32).

## Micro
`SpeechRecognition` en `fr-FR`, `interimResults: true` ; bouton de 72 px en bas ; anneau rouge pulsé pendant l'écoute ;
repli « Écrire » si le navigateur ne gère pas la reconnaissance ; exemples cliquables pour les jurés.

## À ne pas faire
Graphiques décoratifs, dégradés violets, effets de verre, texte anglais, chiffres écrits en dur, couleur seule pour une issue.
