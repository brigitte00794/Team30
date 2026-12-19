// Le contrat entre vos deux parties. Ne le changez qu'ensemble.
import { z } from "zod";

// 1. Ce que l'IA renvoie (extraction du vocal). Aucun montant ici : l'IA ne calcule jamais un prix.
export const Extraction = z.object({
  client_dit: z.string().nullable(),          // nom du client tel que prononce
  machine_dite: z.string().nullable(),        // "chambre froide", "machine a glacons"...
  marque: z.enum(["Polarys", "Glacéo", "Vulcane", "Frigonord", "Thermaline", "Inoxa", "Kalda"]).nullable(),
  type_visite: z.enum(["depannage", "revisite"]).nullable(),
  duree_minutes: z.number().int().positive().nullable(),
  pieces: z.array(z.object({ ref: z.string().nullable(), description: z.string(), quantite: z.number().int().positive() })),
  pieces_manquantes: z.array(z.string()),     // ce qui oblige a revenir
  charge_kg: z.number().positive().nullable(),
  resultat: z.enum(["resolu", "piece_a_commander", "non_resolu", "devis_a_faire"]).nullable(),
  citations: z.array(z.object({ champ: z.string(), extrait: z.string() })), // mots du technicien qui justifient chaque champ
});
export type Extraction = z.infer<typeof Extraction>;

// 2. Ce que les regles codees renvoient. Une entree par decision.
export type Decision = {
  type: "facture" | "garantie" | "question" | "contrat" | "fluides" | "retour" | "devis" | "message";
  issue: "oui" | "non" | "a_verifier";
  montant_ht: number | null;
  lignes: { libelle: string; montant_ht: number }[];
  motif: string;                              // phrase affichee a l'ecran
  source: string;                             // ex. "grille_tarifaire_2026.md"
};

// 3. Signature de la fonction qui relie les deux parties.
export type Traiter = (e: Extraction, matriculeTechnicien: string) => Promise<{
  client_id: string | null;
  machine_id: string | null;
  decisions: Decision[];
  statut: "incomplet" | "a_valider" | "valide_auto";
}>;
