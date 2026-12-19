# Design — 12 Écran du technicien

Route front : `/tech` (et `/` redirige vers un accueil à trois portes : Technicien · Bureau · Direction).

```
┌──────────────────────────────┐
│ Lun. 1 déc. · Tech. E059     │  en-tête fixe (maquette : valeurs d'illustration)
├──────────────────────────────┤
│ 08:00  Pizzeria Fratelli  P1 │  visites (cartes)
│        Chambre froide · ret. │
│ 10:00  Le Saigon Bis      P1 │
│ + Autre intervention         │
└──────────────────────────────┘
        ↓ toucher une visite
┌──────────────────────────────┐
│ Pizzeria Fratelli · CF Kalda │
│ « J'ai changé le compresseur │  bulle du technicien, citations surlignées
│   1 h 20 sur place »         │
│ ┌ Facture ── 412,30 € · Fait ┐│  cartes de décision (cascade)
│ ┌ Garantie Kalda · À valider ┐│
│ ┌ Message client · brouillon ┐│
│                              │
│      ( ● )  Parler           │  micro 72 px, bas de l'écran
│  Écrire · Exemples           │
└──────────────────────────────┘
```

## Composants
`ChoixTechnicien`, `ListeVisites`, `Conversation`, `BulleTechnicien` (surlignage des `citations`), `CarteDecision`,
`QuestionChoix`, `BoutonMicro`.

## Reconnaissance vocale
```ts
const R = window.SpeechRecognition || window.webkitSpeechRecognition;
const rec = new R(); rec.lang = "fr-FR"; rec.interimResults = true; rec.continuous = false;
rec.onresult = e => setTexte(Array.from(e.results).map(r => r[0].transcript).join(" "));
```
Navigateur sans reconnaissance (Firefox, certains iOS) → le bouton micro devient « Écrire » ; les exemples restent.

## Propriétés
- **P1** : aucun texte anglais visible (test qui parcourt les chaînes de `src/tech`).
- **P2** : à 390 × 844, tout est atteignable sans défilement horizontal.
