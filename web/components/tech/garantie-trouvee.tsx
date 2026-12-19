import { ShieldCheck } from "lucide-react";
import { montant } from "@/lib/format";
import type { Decision } from "@/lib/types";

/** L'argent que le technicien n'a pas vu : une garantie à réclamer, trouvée pendant qu'il parle. */
export function GarantieTrouvee({ decisions }: { decisions: Decision[] }) {
  const d = decisions.find((x) => x.type === "garantie" && x.issue !== "bloque" && (x.montant_cents ?? 0) > 0);
  if (!d || d.montant_cents === null) return null;
  const marque = d.titre.match(/^Garantie (\S+) à réclamer$/)?.[1];
  return (
    <section aria-label="Garantie trouvée" className="arrive rounded-carte bg-fait p-5 text-papier">
      <ShieldCheck className="size-7" strokeWidth={1.8} aria-hidden />
      <p className="mt-2 text-[44px] font-bold leading-none tabular-nums">{montant(d.montant_cents)}</p>
      <p className="mt-1.5 text-[19px] font-semibold leading-snug">{marque ? `à récupérer chez ${marque}` : "à récupérer chez le fabricant"}</p>
      <p className="mt-3 text-[17px] leading-snug">Vous n&apos;en avez pas parlé. Dicte l&apos;a trouvé.</p>
      {d.motif.includes("photo de la plaque manquante") && <p className="mt-1 text-[15px] leading-snug opacity-90">Il manque une photo de la plaque.</p>}
    </section>
  );
}
