# Design — 13 Écran du bureau

Route `/bureau`, ordinateur (≥ 1280 px), inspiré des boîtes de réception de Linear et des validations de dépenses de Ramp.

```
┌ Dicte · Bureau ─────────── 37 traitées seules · 9 à valider ─────── [Exporter CSV] ┐
│ Filtres : Tous · Facture · Garantie · Pièce · Fluides · Contrat · Message   Lyon ▾ │
├───────────────────────────────┬────────────────────────────────────────────────────┤
│ ● Facture · Le Comptoir 412 € │ « J'ai changé la pompe, 1 h 20 sur place » (E0xx)   │
│   contrat introuvable         │ Client  Le Comptoir de Jeanne II · 411LY0708 · 0,93 │
│ ● Garantie Glacéo · 236 €     │ Machine Machine à glaçons Glacéo · EQ-… · mise 2025 │
│   photo de plaque manquante   │ ─ Lignes ─────────────────────────────────────────  │
│ ● Contrat · Pizzeria …        │ Déplacement     69,00  facturé  « travel: billed »  │
│   à envoyer par le commercial │ Main-d'œuvre   129,00  facturé  « half-hour… »      │
│                               │ Pompe          214,30  facturé  catalogue           │
│                               │ Pourquoi en attente : contrat introuvable à Lyon    │
│                               │ [A Approuver] [R Refuser] [C Corriger]              │
└───────────────────────────────┴────────────────────────────────────────────────────┘
```
(valeurs d'illustration ; l'écran lit l'API.)

Composants : `ListeDecisions` (virtualisée si > 200), `DetailDecision`, `Lignes`, `Preuves`, `FormulaireCorrection`,
`Brouillon`. Navigation clavier avec `useHotkeys` maison (pas de dépendance lourde).
