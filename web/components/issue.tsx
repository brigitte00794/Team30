import { CheckCircle2, Clock3, OctagonX } from "lucide-react";
import type { Issue as TypeIssue } from "@/lib/types";

const ISSUES = {
  valide: { libelle: "Fait", Icone: CheckCircle2, couleur: "text-fait" },
  a_valider: { libelle: "À valider", Icone: Clock3, couleur: "text-attente" },
  bloque: { libelle: "Bloqué", Icone: OctagonX, couleur: "text-bloque" },
} as const;

/** Toujours couleur + icône + mot, jamais la couleur seule. */
export function Issue({ issue }: { issue: TypeIssue }) {
  const { libelle, Icone, couleur } = ISSUES[issue];
  return (
    <span className={`inline-flex items-center gap-1.5 text-sm font-semibold ${couleur}`}>
      <Icone className="size-4" aria-hidden />
      {libelle}
    </span>
  );
}
