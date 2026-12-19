import type { Exemple } from "./types";

/**
 * Trois phrases de démonstration, sur de vrais clients et de vraies machines des données Brévane.
 * Seul le texte est écrit ici : il part au serveur, qui retrouve le client et calcule les décisions.
 */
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
