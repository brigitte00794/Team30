# Design — 17 Soumission et démo

## Schéma d'orchestration IA (à adapter honnêtement en fin de journée)
```mermaid
flowchart TB
  subgraph Matin["10:00–11:20 · Comprendre"]
    D[Données Brévane<br/>20 CSV/JSONL + 15 entretiens] --> X[Assistant IA d'analyse<br/>requêtes DuckDB, entretiens vs données]
    X --> F[Faits vérifiés<br/>fuite Lyon, garanties, pièces]
    F --> S[Specs atomiques 00–17<br/>EARS + design + tâches]
  end
  subgraph Construire["11:20–16:15 · Construire en parallèle"]
    S --> B1[Stéphane + Copilot agent<br/>back : données, comprendre, décisions]
    S --> B2[Brigitte + Copilot agent<br/>front : technicien, bureau, direction]
    B1 <-->|CONTRAT-API.md| B2
    B1 --> T[Tests des règles<br/>montants recalculés à la main]
  end
  subgraph Executer["À l'exécution"]
    V[Vocal fr-FR du navigateur] --> M[Muse Spark · Meta<br/>texte → bon structuré + citations]
    M --> R[Règles codées<br/>grille, contrats, garanties, fluides]
    R --> H{Cas clair ?}
    H -->|oui| A[Fait automatiquement]
    H -->|non| Q[Validation en un clic]
  end
  T --> CI[Lot de contrôle<br/>50 bons lyonnais réels] --> DEP[Railway / Render<br/>URL publique]
```

## Déroulé de la finale (3 min)
| Temps | Écran | Message |
|---|---|---|
| 0:00 | Direction | « La présidente dit : je suis sûre qu'on facture tout. Les données de Lyon disent le contraire. » + le chiffre |
| 0:30 | Technicien (téléphone) | Dicter un bon réel → les cartes tombent : facture, garantie, pièce, fluides |
| 1:40 | Bureau | Un cas douteux, la clause, un clic ; la correction recalcule |
| 2:20 | Direction | À facturer lundi, lot de contrôle, part des cas traités seuls |
| 2:45 | — | « Un vocal, toutes les décisions. Sans recruter. Déployable lundi chez n'importe quelle PME de Kaoly. » |

## Questions probables (réponses de 20 s)
- *Et si l'IA se trompe de montant ?* — Elle ne calcule aucun montant : les règles codées citent leur clause ; elle ne fait que comprendre.
- *Et si le client est ambigu ?* — L'agent repose la question au technicien avec trois choix, ou la décision part en validation.
- *Comment vous savez que ça marche ?* — Lot de contrôle : 50 bons lyonnais réels, montant comparé à la facture réelle.
- *Pourquoi pas une appli terrain classique ?* — Paris en a une ; elle demande de remplir des écrans. Ici, le technicien parle.
- *Données personnelles ?* — Données fictives ; aucun message n'est envoyé ; seul le texte du bon part vers le modèle.
