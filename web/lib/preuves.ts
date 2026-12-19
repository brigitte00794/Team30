import { jourCourt, montant } from "./format.ts";
import type { Clause, Ligne, Preuve } from "./types.ts";

/** Une preuve du serveur en une phrase lisible. Rend null quand elle ne dit rien d'utile à un humain. */
export function lirePreuve({ source, cle, valeur }: Preuve): string | null {
  if (/^\s*[{[]/.test(valeur) || source === "Modèle de message" || cle === "comparaison_formules_cents") return null; // donnée technique
  const stock = valeur.match(/^camion=(\d+), Gennevilliers=(\d+), Vénissieux=(\d+), seuil=(\d+)$/);
  if (stock) {
    const [camion, gennevilliers, venissieux, seuil] = stock.slice(1).map(Number);
    // Tout à zéro, même le seuil : le stock n'a pas été lu. Mieux vaut ne rien dire.
    if (camion + gennevilliers + venissieux + seuil === 0) return null;
    return `${source} · ${cle} : ${camion} dans le camion, ${gennevilliers} à Gennevilliers, ${venissieux} à Vénissieux`;
  }
  if (cle === "litige_evite_cents") return `${source} · Litige évité : ${montant(Number(valeur))} HT`;
  if (cle === "date_limite") return `${source} · Date limite : ${jourCourt(valeur)}`;
  if (cle === "suggestion_kit") return `${source} · ${valeur}`;
  if (cle === "date_demande") return `${source} · Demandé le ${jourCourt(valeur)}`;
  return `${source} · ${cle} : ${valeur}`;
}

/** Les clauses qui ne sont pas déjà citées sous une ligne. */
export const clausesEnPlus = (clauses: Clause[], lignes: Ligne[]) =>
  clauses.filter((c) => !lignes.some((l) => l.clause.texte === c.texte && l.clause.document === c.document));

/** « Lave-vaisselle à capot Inoxa — cuisine » : la marque n'est ajoutée que si elle n'y est pas déjà. */
export const nomMachine = (libelle: string | null | undefined, marque: string | null | undefined) =>
  [libelle, marque && !libelle?.includes(marque) ? marque : null].filter(Boolean).join(" ");
