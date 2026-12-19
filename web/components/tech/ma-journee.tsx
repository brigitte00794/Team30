"use client";

import { ChevronRight, Plus } from "lucide-react";
import Link from "next/link";
import { AUJOURDHUI, listerVisites } from "@/lib/api";
import { jourCourt, libelleStatutVisite, libelleTypeVisite } from "@/lib/format";
import type { Technicien, Visite } from "@/lib/types";
import { useDonnees } from "@/lib/use-donnees";

/** Les visites du jour du technicien, puis « Autre intervention » pour un bon hors planning (TEC-1). */
export function MaJournee({
  technicien,
  onOuvrir,
  onChanger,
}: {
  technicien: Technicien;
  onOuvrir: (visite: Visite | null) => void;
  onChanger: () => void;
}) {
  const { etat, recharger } = useDonnees(() => listerVisites(technicien.id), `visites-${technicien.id}`);
  const prenom = technicien.nom.split(" ")[0];
  const nombre = etat.statut === "pret" ? etat.donnees.length : null;

  return (
    <div className="mx-auto flex min-h-0 w-full max-w-[430px] flex-1 flex-col sm:border-x sm:border-trait">
      <header className="flex items-center justify-between gap-3 border-b border-trait px-4 py-3">
        <div className="min-w-0">
          <Link href="/" className="font-titre text-[28px] leading-none">
            Dicte
          </Link>
          <p className="truncate text-sm text-gris">
            {jourCourt(AUJOURDHUI)} · {technicien.agence}
          </p>
        </div>
        <button
          type="button"
          onClick={onChanger}
          aria-label={`Changer de technicien (actuellement ${technicien.nom})`}
          className="min-h-12 shrink-0 rounded-full border border-trait bg-carte px-4 text-[15px] font-semibold"
        >
          Changer
        </button>
      </header>

      <main className="min-h-0 flex-1 overflow-y-auto px-4 pb-8 pt-7">
        <h1 className="font-titre text-[40px] leading-none">Bonjour {prenom}</h1>
        <p className="mt-3 text-[17px] text-gris">
          {nombre === null
            ? "Votre journée arrive…"
            : nombre === 0
              ? "Aucune visite prévue aujourd'hui."
              : `${nombre} visite${nombre > 1 ? "s" : ""} prévue${nombre > 1 ? "s" : ""} aujourd'hui.`}
        </p>

        {etat.statut === "erreur" && (
          <div role="alert" className="mt-5 space-y-3">
            <p className="font-medium text-bloque">{etat.message}</p>
            <button type="button" onClick={recharger} className="min-h-12 rounded-full bg-encre px-5 font-semibold text-papier">
              Réessayer
            </button>
          </div>
        )}

        {etat.statut === "pret" && etat.donnees.length > 0 && (
          <ol className="mt-5 space-y-3">
            {etat.donnees.map((v) => (
              <li key={v.planif_id}>
                <CarteVisite visite={v} onOuvrir={() => onOuvrir(v)} />
              </li>
            ))}
          </ol>
        )}

        <button
          type="button"
          onClick={() => onOuvrir(null)}
          className="mt-4 flex min-h-14 w-full items-center justify-center gap-2 rounded-carte border border-dashed border-gris text-[17px] font-semibold"
        >
          <Plus className="size-5" aria-hidden />
          Autre intervention
        </button>
      </main>
    </div>
  );
}

function CarteVisite({ visite: v, onOuvrir }: { visite: Visite; onOuvrir: () => void }) {
  const [debut, fin] = v.creneau.split("-");
  const statut = libelleStatutVisite(v.statut);
  return (
    <button type="button" onClick={onOuvrir} className="flex w-full gap-4 rounded-carte border border-trait bg-carte p-4 text-left shadow-carte">
      <span className="w-14 shrink-0">
        <span className="block text-lg font-bold tabular-nums">{debut}</span>
        {fin && <span className="block text-sm tabular-nums text-gris">{fin}</span>}
      </span>
      <span className="min-w-0 flex-1">
        <span className="block text-[17px] font-semibold leading-snug">{v.client_nom}</span>
        {v.machine_libelle && <span className="block text-[15px] text-gris">{v.machine_libelle}</span>}
        <span className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-sm font-medium">
          <span>{libelleTypeVisite(v.type)}</span>
          {v.priorite === "P1" && <span className="text-accent">Urgent</span>}
          {statut && statut !== "Prévue" && <span>{statut}</span>}
          {v.piece_attendue && <span className="text-gris">Pièce {v.piece_attendue}</span>}
        </span>
      </span>
      <ChevronRight className="size-5 shrink-0 self-center text-gris" aria-hidden />
    </button>
  );
}
