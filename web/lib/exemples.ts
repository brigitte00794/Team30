import type { Exemple, Technicien } from "./types";

/**
 * Un bon des données Brévane (INT-IDF-2026-18888, 8 octobre, Lucas Muller) : le compresseur a été changé
 * sous garantie et aucune demande n'a été déposée. On rejoue le bon ; le serveur retrouve la garantie.
 */
export const CAS_GARANTIE: Exemple & { titre: string; note: string } = {
  titre: "La garantie que tout le monde a oubliée",
  note: "Bon du 8 octobre, rejoué. La vraie date limite est le 7 décembre.",
  technicien: "E084",
  texte: "Je sors de chez Maison Événements Gare 58. Sur l'armoire réfrigérée Glacéo, j'ai changé le compresseur, référence COMP-GLA-100. C'est reparti, 35 minutes sur place.",
};
/** L'auteur du bon rejoué. */
export const TECHNICIEN_DU_CAS: Technicien = { id: "E084", nom: "Lucas Muller", initiales: "LMU", agence: "Gennevilliers" };

/**
 * Trois phrases de démonstration, sur de vrais clients et de vraies machines des données Brévane.
 * Seul le texte est écrit ici : il part au serveur, qui retrouve le client et calcule les décisions.
 */
/** Trois clients de Lyon : l'exemple part toujours d'un technicien de Lyon, pour que chaque profil voie le même résultat. */
export const auteurDeLExemple = (x: Exemple, moi: Technicien) => (moi.agence === "Vénissieux" ? moi.id : x.technicien);

export const EXEMPLES: (Exemple & { titre: string })[] = [
  {
    titre: "Une réparation à facturer",
    technicien: "E109",
    texte: "Je sors du Comptoir du Coin Gare 48. Sur la chambre froide Glacéo, j'ai changé le régulateur, référence REGUL-GLA-100. C'est reparti, 1h20 sur place.",
  },
  {
    titre: "Un client sous contrat Premium",
    technicien: "E097",
    texte: "Je suis passé au Fournil Carré Gare 56. Le lave-vaisselle Kalda ne vidangeait plus, j'ai changé la pompe, référence POMPE-KAL-100. C'est reparti, 50 minutes sur place.",
  },
  {
    titre: "Une pièce qui manque",
    technicien: "E101",
    texte: "Je suis à la Maison des Lilas Centre 52. Le lave-vaisselle Inoxa est en panne, il me manquait la pompe, référence POMPE-INO-100. Je dois repasser, 45 minutes sur place.",
  },
];
