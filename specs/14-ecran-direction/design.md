# Design — 14 Écran de la direction

Route `/direction`. Une seule page, trois colonnes qui reprennent les trois questions du CODIR ; un très grand chiffre par
colonne (≥ 56 px, chiffres tabulaires), deux ou trois chiffres secondaires dessous, puis la bande du lot de contrôle.

```
┌ Où on perd de l'argent ┐┌ Ce qu'on change lundi ┐┌ Ce que l'IA absorbe ┐
│  000 000 €             ││  00 000 €             ││  00 %               │
│  non facturés (Lyon)   ││  encore facturables   ││  décisions seules   │
│  · à tort : 000        ││  · garanties : 00     ││  · bons : 00        │
│  · garanties : 000 €   ││  · fluides : 00       ││  · charges : 00     │
└────────────────────────┘└───────────────────────┘└─────────────────────┘
 Lot de contrôle : 50 bons lyonnais réels · 00 % exacts à 1 € près · mode : modèle
```
Les compteurs montent de 0 à la valeur à l'ouverture (animation de 900 ms, spec 15). Tiroir de détails : tableau simple,
tri par montant. Aucun graphique décoratif : un écran, une idée, un gros chiffre par question.
