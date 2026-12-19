"use client";

import { Check, ChevronDown, Copy, FileSignature, FileText, MessageSquare, Package, Receipt, ShieldCheck, Wind } from "lucide-react";
import { useState } from "react";
import { montant } from "@/lib/format";
import { clausesEnPlus } from "@/lib/preuves";
import { lienWhatsapp, numeroRetenu } from "@/lib/whatsapp";
import type { Clause, Decision, Ligne, TypeDecision } from "@/lib/types";
import { Issue } from "./issue";

export const ICONES: Record<TypeDecision, typeof Receipt> = {
  facture: Receipt,
  garantie: ShieldCheck,
  piece_retour: Package,
  fluides: Wind,
  contrat: FileSignature,
  devis: FileText,
  message_client: MessageSquare,
};

/** Une décision de Dicte : quoi, combien, son issue et pourquoi (spec 12, TEC-3.1). */
export function CarteDecision({ decision: d }: { decision: Decision }) {
  const Icone = ICONES[d.type] ?? FileText;
  const detaillee = d.lignes.length > 0 || d.clauses.length > 0;
  return (
    <article className="rounded-carte border border-trait bg-carte shadow-carte">
      <div className="flex gap-3 p-4">
        <Icone className="mt-0.5 size-6 shrink-0" strokeWidth={1.8} aria-hidden />
        <div className="min-w-0 flex-1">
          <div className="flex items-baseline justify-between gap-3">
            <h3 className="text-[17px] font-semibold leading-snug text-balance">{d.titre}</h3>
            {d.montant_cents !== null && !(d.type === "piece_retour" && d.montant_cents === 0) && (
              <p className="shrink-0 whitespace-nowrap text-xl font-bold tabular-nums">
                {montant(d.montant_cents)}
                <span className="ml-1 text-xs font-medium text-gris">HT</span>
              </p>
            )}
          </div>
          <p className="mt-1">
            <Issue issue={d.issue} />
          </p>
          <p className="mt-1 text-[15px] leading-snug text-pretty text-gris">{d.motif}</p>
        </div>
      </div>

      {d.brouillon && <Brouillon texte={d.brouillon} replie whatsapp={d.type === "message_client"} />}

      {detaillee && (
        <details className="group border-t border-trait">
          <summary className="flex min-h-12 cursor-pointer list-none items-center justify-between px-4 text-[15px] font-semibold [&::-webkit-details-marker]:hidden">
            Pourquoi ?
            <ChevronDown className="size-5 text-gris transition-transform group-open:rotate-180 motion-reduce:transition-none" aria-hidden />
          </summary>
          <div className="space-y-3 px-4 pb-4">
            {d.lignes.length > 0 && <Lignes lignes={d.lignes} />}
            {clausesEnPlus(d.clauses, d.lignes).map((c) => (
              <CitationClause key={c.document + c.texte} clause={c} />
            ))}
          </div>
        </details>
      )}
    </article>
  );
}

/** Lignes facturées ou offertes, chacune avec la clause qui la justifie. */
export function Lignes({ lignes }: { lignes: Ligne[] }) {
  return (
    <ul className="divide-y divide-trait">
      {lignes.map((l, i) => (
        <li key={i} className="py-2.5 first:pt-0">
          <div className="flex justify-between gap-3">
            <span>
              {l.libelle}
              {l.quantite !== 1 && (
                <span className="text-gris"> · {l.quantite.toLocaleString("fr-FR")} × {montant(l.pu_cents)}</span>
              )}
            </span>
            <span className="whitespace-nowrap font-semibold tabular-nums">{l.offert ? "Offert" : montant(l.total_cents)}</span>
          </div>
          <CitationClause clause={l.clause} />
        </li>
      ))}
    </ul>
  );
}

export function CitationClause({ clause }: { clause: Clause }) {
  return (
    <p className="mt-0.5 text-sm leading-snug text-gris">
      « {clause.texte} » <span className="whitespace-nowrap">· {clause.document}</span>
    </p>
  );
}

/** Réclamation, devis ou message : toujours un brouillon que l'humain copie et envoie lui-même. */
export function Brouillon({ texte, replie = false, whatsapp = false }: { texte: string; replie?: boolean; whatsapp?: boolean }) {
  const [etat, setEtat] = useState<"" | "copie" | "refuse">("");
  async function copier() {
    try {
      await navigator.clipboard.writeText(texte);
      setEtat("copie");
    } catch {
      setEtat("refuse");
    }
    setTimeout(() => setEtat(""), 2500);
  }
  return (
    <div className="border-t border-trait px-4 py-3">
      <div className="flex items-center justify-between gap-3">
        <p className="text-[15px] font-semibold">
          Brouillon <span className="font-normal text-gris">· non envoyé</span>
        </p>
        <button
          type="button"
          onClick={copier}
          className="inline-flex min-h-12 items-center gap-1.5 rounded-full border border-trait bg-carte px-4 text-[15px] font-semibold"
        >
          {etat === "copie" ? <Check className="size-4" aria-hidden /> : <Copy className="size-4" aria-hidden />}
          {etat === "copie" ? "Copié" : etat === "refuse" ? "Copie impossible" : "Copier"}
        </button>
      </div>
      {whatsapp && (
        <a
          href={lienWhatsapp(texte)}
          onClick={(e) => {
            e.currentTarget.href = lienWhatsapp(texte, numeroRetenu());
          }}
          target="_blank"
          rel="noopener noreferrer"
          className="mt-2 inline-flex min-h-12 items-center gap-1.5 rounded-full bg-encre px-4 text-[15px] font-semibold text-white"
        >
          <MessageSquare className="size-4" aria-hidden />
          Ouvrir dans WhatsApp
        </a>
      )}
      <p className={`mt-1 whitespace-pre-line text-[15px] leading-snug text-gris ${replie ? "line-clamp-3" : ""}`}>{texte}</p>
    </div>
  );
}
