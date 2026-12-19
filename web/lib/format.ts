import type { Chiffre, Decision, Issue, TypeDecision } from "./types";

// Formats et libellés d'affichage. Rien ici ne calcule un montant, une issue ou une date :
// on met en forme ce que le serveur renvoie, et on traduit ses codes en mots simples.

const euros = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" });
/** Les montants arrivent du serveur en centimes entiers. Ici on les affiche, on ne les calcule pas. */
export const montant = (cents: number) => euros.format(cents / 100);

/** 80 → « 1 h 20 », 45 → « 45 min ». */
export function duree(minutes: number): string {
  if (minutes < 60) return `${minutes} min`;
  const heures = Math.floor(minutes / 60);
  const reste = minutes % 60;
  return reste === 0 ? `${heures} h` : `${heures} h ${String(reste).padStart(2, "0")}`;
}

// Fuseau UTC : une date ISO « 2026-12-01 » doit rester le 1er décembre partout.
const jour = new Intl.DateTimeFormat("fr-FR", { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" });
const jourLong = new Intl.DateTimeFormat("fr-FR", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

/** « 2026-12-01 » → « Mar. 1 déc. » */
export function jourCourt(iso: string): string {
  const texte = jour.format(new Date(`${iso.slice(0, 10)}T00:00:00Z`));
  return texte.charAt(0).toUpperCase() + texte.slice(1);
}

/** « 2026-12-01 » → « 1er décembre 2026 », « 2026-11-16 » → « 16 novembre 2026 » */
export const dateLongue = (iso: string) =>
  jourLong.format(new Date(`${iso.slice(0, 10)}T00:00:00Z`)).replace(/^1 /, "1er ");

export const LIBELLE_ISSUE: Record<Issue, string> = { valide: "Fait", a_valider: "À valider", bloque: "Bloqué" };

export const LIBELLE_TYPE: Record<TypeDecision, string> = {
  facture: "Factures",
  garantie: "Garanties",
  piece_retour: "Pièces",
  fluides: "Fluides",
  contrat: "Contrats",
  devis: "Devis",
  message_client: "Messages",
};

const TYPES_VISITE: Record<string, string> = { depannage: "Dépannage", preventive: "Visite préventive", revisite: "Retour avec la pièce" };
/** Une valeur inconnue devient « Intervention », jamais un code brut. */
export const libelleTypeVisite = (type: string) => TYPES_VISITE[type] ?? "Intervention";

const STATUTS_VISITE: Record<string, string> = { planifiee: "Prévue", en_cours: "En cours", en_attente_piece: "Pièce attendue" };
/** Une valeur inconnue n'affiche rien plutôt qu'un code brut. */
export const libelleStatutVisite = (statut: string): string | null => STATUTS_VISITE[statut] ?? null;

// Ordre de lecture des cartes : l'argent d'abord, le message au client en dernier.
const ORDRE: TypeDecision[] = ["facture", "garantie", "piece_retour", "fluides", "contrat", "devis", "message_client"];
export function trierDecisions<T extends Pick<Decision, "type">>(decisions: T[]): T[] {
  const rang = (type: TypeDecision) => (ORDRE.includes(type) ? ORDRE.indexOf(type) : ORDRE.length);
  return [...decisions].sort((a, b) => rang(a.type) - rang(b.type));
}

const nombre = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 0 });
const pourcent = new Intl.NumberFormat("fr-FR", { style: "percent", maximumFractionDigits: 0 });

/**
 * Gros chiffre de l'écran Direction. `valeur` est déjà calculée par le serveur ; on peut lui passer
 * une valeur intermédiaire pendant l'animation du compteur. Au-delà de 10 000 €, on parle en k€.
 * `finale` : la valeur d'arrivée du compteur, qui fixe l'unité pour que l'affichage ne saute pas en route.
 */
export function formaterChiffre(c: Pick<Chiffre, "unite" | "environ">, valeur: number | null, finale = valeur): string {
  if (valeur === null) return "—";
  const prefixe = c.environ ? "≈ " : "";
  if (c.unite === "pourcent") return prefixe + pourcent.format(valeur / 100);
  if (c.unite === "nombre") return prefixe + nombre.format(valeur);
  if (Math.abs(finale ?? valeur) >= 1_000_000) return `${prefixe}${nombre.format(valeur / 100_000)} k€`;
  return prefixe + montant(valeur);
}
