"use client";

import { useId, useState } from "react";
import type { Question as TypeQuestion } from "@/lib/types";

/** Relance de Dicte au technicien, comme un message : on répond d'un toucher (spec 12, TEC-3.2). */
export function Question({
  question: q,
  occupe,
  surReponse,
}: {
  question: TypeQuestion;
  occupe: boolean;
  surReponse: (valeur: string, libelle: string) => void;
}) {
  const [valeur, setValeur] = useState("");
  const id = useId();
  // « Plaque illisible » seul : c'est une porte de sortie, la vraie réponse est libre (CONTRAT-API).
  const libre = q.choix.every((c) => c.valeur === "illisible");
  return (
    <section aria-labelledby={id} className="mr-6 rounded-[18px] rounded-bl-md border-[1.5px] border-encre bg-carte p-4">
      <p className="text-sm text-gris">
        <span className="font-titre text-lg text-encre">Dicte</span> demande :
      </p>
      <h3 id={id} className="mt-0.5 text-[17px] font-semibold leading-snug text-balance">
        {q.texte}
      </h3>
      {q.choix.length > 0 && (
        <div className="mt-3 flex flex-wrap gap-2">
          {q.choix.map((c, i) => (
            <button
              key={c.valeur}
              type="button"
              disabled={occupe}
              onClick={() => surReponse(c.valeur, c.libelle)}
              // Le serveur range les choix du plus probable au moins probable : le premier est mis en avant.
              className={`min-h-12 rounded-full px-4 text-[15px] font-semibold disabled:opacity-40 ${
                i === 0 && !libre ? "bg-encre text-papier" : "border border-encre bg-carte"
              }`}
            >
              {c.libelle}
            </button>
          ))}
        </div>
      )}
      {libre && (
        <form
          className="mt-3 flex gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            if (valeur.trim()) surReponse(valeur.trim(), valeur.trim());
          }}
        >
          <label className="min-w-0 flex-1">
            <span className="sr-only">Votre réponse</span>
            <input
              value={valeur}
              onChange={(e) => setValeur(e.target.value)}
              placeholder={q.id === "plaque" ? "12 kg R449A" : undefined}
              autoComplete="off"
              className="h-12 w-full rounded-lg border border-gris bg-carte px-3 text-lg"
            />
          </label>
          <button
            type="submit"
            disabled={occupe || !valeur.trim()}
            className="h-12 rounded-lg bg-encre px-5 font-semibold text-papier disabled:opacity-40"
          >
            Répondre
          </button>
        </form>
      )}
    </section>
  );
}
