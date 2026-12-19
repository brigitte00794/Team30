// Copie de dicte-specs/specs/CONTRAT-API.md. Ne la changez qu'ensemble, des deux côtés.
export type Issue = "valide" | "a_valider" | "bloque";
export type TypeDecision = "facture" | "garantie" | "piece_retour" | "fluides" | "contrat" | "devis" | "message_client";
export type Agence = "Gennevilliers" | "Vénissieux";

export interface Citation { champ: string; extrait: string }
export interface Clause { document: string; texte: string }
export interface Preuve { source: string; cle: string; valeur: string }

export interface Bon {
  id: string;
  technicien: string;
  agence: Agence;
  date: string;
  texte: string;
  /** Traduction anglaise pour le jury, si le serveur la donne. Jamais utilisée pour calculer. */
  texte_en?: string | null;
  client: { ref: string | null; nom: string | null; confiance: number };
  machine: { id: string | null; libelle: string | null; marque: string | null; confiance: number };
  pieces: { ref: string | null; libelle: string; quantite: number; confiance: number }[];
  duree_sur_site_min: number | null;
  resultat: "resolu" | "piece_a_commander" | "non_resolu" | "devis_a_faire" | null;
  contrat: { id: string | null; formule: "Essentiel" | "Confort" | "Premium" | null };
  citations: Citation[];
}

export interface Ligne { libelle: string; quantite: number; pu_cents: number; total_cents: number; offert: boolean; clause: Clause }

export interface Decision {
  id: string;
  bon_id: string;
  type: TypeDecision;
  issue: Issue;
  titre: string;
  montant_cents: number | null;
  lignes: Ligne[];
  motif: string;
  clauses: Clause[];
  preuves: Preuve[];
  brouillon: string | null;
  statut: "en_attente" | "approuvee" | "refusee" | "corrigee" | "auto";
}

/** Sans choix proposé, la réponse est libre (ex. la charge lue sur la plaque). */
export interface Question { id: string; texte: string; choix: { valeur: string; libelle: string }[] }

export interface Technicien { id: string; nom: string; initiales: string; agence: Agence }
export interface Exemple { texte: string; technicien: string; attendu?: unknown }
export interface ReponseBon { bon: Bon; questions: Question[]; decisions: Decision[] }

/** GET /api/techniciens/{id}/visites?date= */
export interface Visite {
  planif_id: string;
  creneau: string;
  client_nom: string;
  client_ref: string;
  equipement_id: string;
  /** Proposé au back, absent du contrat : libellé lisible de la machine. L'écran s'en passe s'il manque. */
  machine_libelle?: string | null;
  type: string;
  priorite: string;
  statut: string;
  piece_attendue: string | null;
}

/** GET /api/file : une décision avec le bon dont elle vient. */
export interface DecisionFile extends Decision { bon: Bon }

/** POST /api/decisions/{id} */
export type ChampCorrige = "client" | "machine" | "piece" | "duree";
export type Action =
  | { action: "approuver" }
  | { action: "refuser"; motif: string }
  | { action: "corriger"; champs: Partial<Record<ChampCorrige, string>>; motif?: string };

// ---------------------------------------------------------------------------------------------
// PROPOSITION À VALIDER AVEC LE BACK : le contrat donne seulement GET /api/direction →
// {fuite: {...}, a_facturer_lundi: {...}, garanties: {...}, fluides: {...}, taux_auto, lot_controle: {...}}.
// L'écran Direction a besoin de la forme ci-dessous ; le serveur écrit les libellés, le front affiche.
// ---------------------------------------------------------------------------------------------
export interface Chiffre {
  /** Clé pour GET /api/direction/{indicateur}/details */
  indicateur: string;
  libelle: string;
  /** null = pas encore calculé par le serveur */
  valeur: number | null;
  unite: "cents" | "pourcent" | "nombre";
  environ?: boolean;
}
export interface ColonneDirection { titre: string; principal: Chiffre; phrase: string; secondaires: Chiffre[] }
export interface Direction {
  date_donnees: string;
  colonnes: ColonneDirection[];
  garanties?: { nb_lignes: number; montant_cents: number };
  lot_controle: { indicateur: string; bons: number; exacts_pct: number | null; mode: "modele" | "regles" };
}
export interface DetailsIndicateur {
  titre: string;
  colonnes: { cle: string; libelle: string; type: "texte" | "cents" | "date" | "nombre" }[];
  lignes: Record<string, string | number | null>[];
}
