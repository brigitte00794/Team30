"use client";

import { ChevronRight } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { listerTechniciens } from "@/lib/api";
import type { Agence, Technicien } from "@/lib/types";
import { useDonnees } from "@/lib/use-donnees";

const AGENCES: [Agence, string][] = [
  ["Vénissieux", "Lyon"],
  ["Gennevilliers", "Paris"],
];

/** Premier lancement sur le téléphone : le technicien se choisit une fois (spec 12, TEC-1.1). */
export function ChoixTechnicien({ onChoix }: { onChoix: (t: Technicien) => void }) {
  const { etat, recharger } = useDonnees(listerTechniciens, "techniciens");
  const [agence, setAgence] = useState<Agence>("Vénissieux");
  const liste = etat.statut === "pret" ? etat.donnees.filter((t) => t.agence === agence) : [];

  return (
    <div className="mx-auto flex min-h-0 w-full max-w-[430px] flex-1 flex-col sm:border-x sm:border-trait">
      <header className="border-b border-trait px-4 py-3">
        <Link href="/" className="font-titre text-[28px] leading-none">
          Dicte
        </Link>
      </header>
      <main className="min-h-0 flex-1 overflow-y-auto px-4 pb-8 pt-7">
        <h1 className="font-titre text-[40px] leading-none">Qui êtes-vous ?</h1>
        <p className="mt-3 text-[17px] text-gris">Votre journée s&apos;ouvre ensuite. Le téléphone s&apos;en souviendra.</p>

        <div role="group" aria-label="Agence" className="mt-6 grid grid-cols-2 gap-1 rounded-full border border-trait bg-carte p-1">
          {AGENCES.map(([valeur, ville]) => (
            <button
              key={valeur}
              type="button"
              aria-pressed={agence === valeur}
              onClick={() => setAgence(valeur)}
              className={`min-h-12 rounded-full text-[15px] font-semibold ${agence === valeur ? "bg-encre text-papier" : ""}`}
            >
              {ville} · {valeur}
            </button>
          ))}
        </div>

        {etat.statut === "chargement" && <p className="mt-6 text-gris">Chargement des techniciens…</p>}
        {etat.statut === "erreur" && (
          <div role="alert" className="mt-6 space-y-3">
            <p className="font-medium text-bloque">{etat.message}</p>
            <button type="button" onClick={recharger} className="min-h-12 rounded-full bg-encre px-5 font-semibold text-papier">
              Réessayer
            </button>
          </div>
        )}
        {etat.statut === "pret" && (
          <ul className="mt-5 divide-y divide-trait border-y border-trait">
            {liste.map((t) => (
              <li key={t.id}>
                <button type="button" onClick={() => onChoix(t)} className="flex min-h-16 w-full items-center gap-3 py-2 text-left">
                  <span className="grid size-11 shrink-0 place-items-center rounded-full bg-encre text-sm font-semibold text-papier" aria-hidden>
                    {t.initiales}
                  </span>
                  <span className="flex-1 text-[17px] font-semibold">{t.nom}</span>
                  <ChevronRight className="size-5 text-gris" aria-hidden />
                </button>
              </li>
            ))}
            {liste.length === 0 && <li className="py-4 text-gris">Aucun technicien dans cette agence.</li>}
          </ul>
        )}
      </main>
    </div>
  );
}
