// Tous les appels au serveur passent par ici, en chemin relatif : next.config.ts redirige /api vers le back.
import { presenter, texteClair } from "./presentation";
import type {
  Action,
  Bon,
  ChampCorrige,
  Decision,
  DecisionFile,
  DetailsIndicateur,
  Direction,
  Exemple,
  ReponseBon,
  Technicien,
  TypeDecision,
  Visite,
} from "./types";

/** Données d'exemple, seulement si NEXT_PUBLIC_MOCKS=1. Ne jamais l'activer sur le site rendu au jury. */
export const MAQUETTE = process.env.NEXT_PUBLIC_MOCKS === "1";

/** « Aujourd'hui » dans l'application (CONTRAT-API.md) : date d'export des données, début de la semaine planifiée. */
export const AUJOURDHUI = "2026-12-01";

/** Export CSV des factures approuvées ou automatiques (servi par le back). */
export const URL_EXPORT_FACTURES = "/api/export/factures.csv";

/** Réponses techniques du serveur, qui ne diraient rien à un technicien. */
const TECHNIQUES = ["Not Found", "Method Not Allowed", "Route inconnue"];
const PANNE = "Le service ne répond pas. Vérifiez votre connexion et réessayez.";

async function appeler<T>(chemin: string, corps?: unknown): Promise<T> {
  let r: Response;
  try {
    r = await fetch(`/api${chemin}`, {
      signal: AbortSignal.timeout(45_000),
      ...(corps === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corps) }),
    });
  } catch {
    throw new Error(PANNE);
  }
  if (r.status === 429) throw new Error("Trop de demandes en même temps. Réessayez dans une minute.");
  const type = r.headers.get("content-type") ?? "";
  if (r.status === 503) throw new Error("Le service démarre. Réessayez dans quelques secondes.");
  if (!r.ok) {
    // Une action refusée dit pourquoi (« Client inconnu… », « Décision bloquée… ») : on le montre.
    const detail = type.includes("json") ? (await r.json().catch(() => null))?.detail : null;
    throw new Error(r.status < 500 && typeof detail === "string" && !TECHNIQUES.includes(detail) ? texteClair(detail) : PANNE);
  }
  if (!type.includes("json")) throw new Error(PANNE);
  return presenter((await r.json()) as T);
}

// La condition est écrite en entier ici pour que les exemples soient retirés du site en production.
const maquetteTechnicien = () =>
  process.env.NEXT_PUBLIC_MOCKS === "1" ? import("@/mocks/technicien") : Promise.reject(new Error(PANNE));
const maquetteBureau = () =>
  process.env.NEXT_PUBLIC_MOCKS === "1" ? import("@/mocks/bureau") : Promise.reject(new Error(PANNE));
const maquetteDirection = () =>
  process.env.NEXT_PUBLIC_MOCKS === "1" ? import("@/mocks/direction") : Promise.reject(new Error(PANNE));

// --- Technicien (spec 12) ---

export const listerTechniciens = async (): Promise<Technicien[]> =>
  MAQUETTE ? (await maquetteTechnicien()).techniciens : appeler("/techniciens");

export const listerVisites = async (technicien: string, date = AUJOURDHUI): Promise<Visite[]> =>
  MAQUETTE
    ? ((await maquetteTechnicien()).visites[technicien] ?? [])
    : appeler(`/techniciens/${encodeURIComponent(technicien)}/visites?date=${date}`);

export const listerExemples = async (): Promise<Exemple[]> =>
  MAQUETTE ? (await maquetteTechnicien()).exemples : appeler("/exemples");

export const envoyerBon = async (technicien: string, texte: string, planifId?: string): Promise<ReponseBon> =>
  MAQUETTE
    ? (await maquetteTechnicien()).envoyerBon(technicien, texte)
    : appeler("/bons", { technicien, texte, ...(planifId ? { planif_id: planifId } : {}) });

export const repondre = async (bonId: string, questionId: string, valeur: string): Promise<ReponseBon> =>
  MAQUETTE
    ? (await maquetteTechnicien()).repondre(questionId)
    : appeler(`/bons/${encodeURIComponent(bonId)}/reponses`, { question_id: questionId, valeur });

// --- Bureau (spec 13) ---

// Le serveur envoie pour l'instant un bon résumé ({client_nom, machine_libelle…}) : on complète les champs
// absents pour que l'écran s'affiche. S'il envoie le bon entier, il passe tel quel.
type BonRecu = Partial<Bon> & { client_nom?: string | null; machine_libelle?: string | null };
type DecisionRecue = Omit<DecisionFile, "bon"> & { bon: BonRecu };
const completer = (b: BonRecu): Bon => ({
  id: "", technicien: "", agence: "Vénissieux", date: "", texte: "",
  client: { ref: null, nom: b.client_nom ?? null, confiance: 0 },
  machine: { id: null, libelle: b.machine_libelle ?? null, marque: null, confiance: 0 },
  pieces: [], duree_sur_site_min: null, resultat: null, contrat: { id: null, formule: null }, citations: [],
  ...b,
});

/** Les champs du formulaire, sous les noms et les types que le serveur attend. */
const pourLeServeur = ({ client, machine, piece, duree }: Partial<Record<ChampCorrige, string>>) => ({
  ...(client ? { client } : {}),
  ...(machine ? { machine } : {}),
  ...(piece ? { pieces: [{ index: 0, ref: piece }] } : {}),
  ...(duree ? { duree_sur_site_min: Number(duree) } : {}),
});

export const listerFile = async (statut: Decision["statut"], type?: TypeDecision): Promise<DecisionFile[]> =>
  MAQUETTE
    ? (await maquetteBureau()).file(statut, type)
    : (await appeler<DecisionRecue[]>(`/file?statut=${statut}${type ? `&type=${type}` : ""}`)).map((d) => ({ ...d, bon: completer(d.bon) }));

export const agir = async (decisionId: string, action: Action): Promise<Decision> =>
  MAQUETTE
    ? (await maquetteBureau()).agir(decisionId, action)
    : appeler(`/decisions/${encodeURIComponent(decisionId)}`, action.action === "corriger" ? { ...action, champs: pourLeServeur(action.champs) } : action);

/** Le technicien corrige son bon : les décisions de la première version sont refusées, pour ne pas facturer deux fois. */
export const annulerBon = async (decisions: Decision[]): Promise<void> => {
  if (MAQUETTE) return;
  for (const d of decisions) await agir(d.id, { action: "refuser", motif: "Bon corrigé par le technicien" });
};

// --- Direction (spec 14) ---

export const lireDirection = async (): Promise<Direction> =>
  MAQUETTE ? (await maquetteDirection()).direction : appeler("/direction");

export const lireDetails = async (indicateur: string): Promise<DetailsIndicateur> =>
  MAQUETTE ? (await maquetteDirection()).details(indicateur) : appeler(`/direction/${encodeURIComponent(indicateur)}/details`);
