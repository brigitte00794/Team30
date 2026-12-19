# Contrat d'interface front ↔ back (à respecter des deux côtés)

Toutes les routes sont sous `/api`. JSON en `snake_case`. Montants en **centimes entiers** (`montant_cents`), dates ISO.
Le front affiche ; il ne calcule ni montant ni issue. Pendant le développement, le front peut lire `frontend/src/mocks/*.json`
(mêmes formes), **jamais en production** (`VITE_MOCKS=0` par défaut).

## Types
```ts
type Issue = "valide" | "a_valider" | "bloque";          // ALLOW / REQUIRE_APPROVAL / BLOCK ; bloque > a_valider > valide
type TypeDecision = "facture" | "garantie" | "piece_retour" | "fluides" | "contrat" | "devis" | "message_client";

interface Citation { champ: string; extrait: string }                 // mot à mot dans le texte du technicien
interface Clause   { document: string; texte: string }                // ex. "conditions_contrats_2026.md", "Breakdown repair: labor — billed"
interface Preuve   { source: string; cle: string; valeur: string }    // ex. "parc_equipements.csv", "EQ-241156", "mise en service 2025-02-10"

interface Bon {
  id: string; technicien: string; agence: "Gennevilliers" | "Vénissieux"; date: string; texte: string;
  client:  { ref: string | null; nom: string | null; confiance: number };
  machine: { id: string | null; libelle: string | null; marque: string | null; confiance: number };
  pieces:  { ref: string | null; libelle: string; quantite: number; confiance: number }[];
  duree_sur_site_min: number | null;
  resultat: "resolu" | "piece_a_commander" | "non_resolu" | "devis_a_faire" | null;
  contrat: { id: string | null; formule: "Essentiel" | "Confort" | "Premium" | null };
  citations: Citation[];
}
interface Ligne    { libelle: string; quantite: number; pu_cents: number; total_cents: number; offert: boolean; clause: Clause }
interface Decision {
  id: string; bon_id: string; type: TypeDecision; issue: Issue; titre: string;   // titre court en français
  montant_cents: number | null; lignes: Ligne[]; motif: string;                 // motif = une phrase pour un humain
  clauses: Clause[]; preuves: Preuve[]; brouillon: string | null;               // brouillon = réclamation, devis ou message
  statut: "en_attente" | "approuvee" | "refusee" | "corrigee" | "auto";
}
interface Question { id: string; texte: string; choix: { valeur: string; libelle: string }[] }   // relance au technicien
```

## Routes
| Méthode | Route | Corps | Réponse | Spec |
|---|---|---|---|---|
| GET | `/api/health` | — | `{ok, version, donnees_chargees, mode_modele}` | 00 |
| GET | `/api/techniciens` | — | `[{id, nom, initiales, agence}]` | 01 |
| GET | `/api/techniciens/{id}/visites?date=2026-12-01` | — | `[{planif_id, creneau, client_nom, client_ref, equipement_id, type, priorite, statut, piece_attendue}]` | 01 |
| POST | `/api/bons` | `{technicien, texte, planif_id?}` | `{bon: Bon, questions: Question[], decisions: Decision[]}` | 02–09 |
| POST | `/api/bons/{id}/reponses` | `{question_id, valeur}` | `{bon, questions, decisions}` | 02 |
| GET | `/api/file?statut=en_attente&type=` | — | `Decision[]` (chacune avec son `bon` entier : `Bon`) | 10 |
| POST | `/api/decisions/{id}` | `{action: "approuver" \| "refuser" \| "corriger", champs?, motif?}` | `Decision` | 10 |
| GET | `/api/export/factures.csv` | — | CSV des factures approuvées ou auto | 10 |
| GET | `/api/direction` | — | `{fuite: {...}, a_facturer_lundi: {...}, garanties: {...}, fluides: {...}, taux_auto, lot_controle: {...}}` | 11 |
| GET | `/api/direction/{indicateur}/details` | — | lignes sources de l'indicateur | 11 |
| GET | `/api/exemples` | — | 5 bons historiques réels pour la démo `[{texte, technicien, attendu}]` | 11 |
| GET | `/api/regles` | — | `[{id, famille, texte, clause}]` | 04–07 |

Date du « jour » dans l'application : `2026-12-01` (date d'export des données, début de la semaine planifiée), réglable par
`DICTE_AUJOURDHUI`. Un bon non facturé six semaines après l'intervention n'est plus facturable (conditions des contrats).
