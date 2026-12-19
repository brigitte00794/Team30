// File d'exemple du bureau, chargée seulement si NEXT_PUBLIC_MOCKS=1 : les décisions des deux bons de démo.
// La vraie file vient du serveur (GET /api/file), triée par montant décroissant ; la maquette fait de même.
import type { Action, Decision, DecisionFile, TypeDecision } from "@/lib/types";
import { reponseComptoir, reponseResto } from "./technicien";

const bons = [reponseResto("E097"), reponseComptoir("E104")];
const statuts = new Map<string, Decision["statut"]>();

const toutes = (): DecisionFile[] =>
  bons.flatMap((r) => r.decisions.map((d) => ({ ...d, statut: statuts.get(d.id) ?? d.statut, bon: r.bon })));

export function file(statut: Decision["statut"], type?: TypeDecision): DecisionFile[] {
  return toutes()
    .filter((d) => d.statut === statut && (!type || d.type === type))
    .sort((a, b) => (b.montant_cents ?? -1) - (a.montant_cents ?? -1));
}

/** La maquette ne recalcule rien : elle change seulement le statut, comme le ferait le serveur. */
export function agir(id: string, action: Action): Decision {
  const trouvee = toutes().find((d) => d.id === id);
  if (!trouvee) throw new Error("Cette décision n'existe plus. Rechargez la page.");
  if (trouvee.issue === "bloque" && action.action === "approuver") {
    throw new Error("Décision bloquée : elle ne peut pas être approuvée tant que la cause reste vraie.");
  }
  const statut = action.action === "approuver" ? "approuvee" : action.action === "refuser" ? "refusee" : "corrigee";
  statuts.set(id, statut);
  const decision: Decision = { ...trouvee, statut };
  delete (decision as Partial<DecisionFile>).bon;
  return decision;
}
