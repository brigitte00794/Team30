"use client";

import { Check, Pencil, Square, Volume2 } from "lucide-react";
import Link from "next/link";
import { useEffect, useState, useSyncExternalStore } from "react";
import { duree } from "@/lib/format";
import type { Bon } from "@/lib/types";

const RESULTATS: Record<NonNullable<Bon["resultat"]>, string> = {
  resolu: "C'est réparé.",
  piece_a_commander: "Il faut commander une pièce.",
  non_resolu: "Ce n'est pas encore réparé.",
  devis_a_faire: "Il faut faire un devis.",
};

/** Le bon en phrases courtes. Ce qui n'a pas été compris est dit aussi : le technicien voit ce qui manque. */
export function phrases(bon: Bon): string[] {
  const pieces = bon.pieces.map((p) => (p.quantite > 1 ? `${p.quantite} ${p.libelle}` : p.libelle)).join(", ");
  return [
    bon.client.ref ? `Client : ${bon.client.nom}.` : "Je n'ai pas bien compris le client.",
    ...(pieces ? [`Pièce : ${pieces}.`] : []),
    bon.duree_sur_site_min !== null ? `Temps sur place : ${duree(bon.duree_sur_site_min)}.` : "Je n'ai pas compris le temps passé.",
    bon.resultat ? RESULTATS[bon.resultat] : "Je n'ai pas compris si c'est réparé.",
  ];
}

const rien = () => () => {};

/** « C'est bien ça ? » : lu à l'écran ou écouté, puis confirmé d'un seul toucher. */
export function Compris({ bon, aValider, occupe, onCorriger }: { bon: Bon; aValider: boolean; occupe: boolean; onCorriger: () => void }) {
  const [confirme, setConfirme] = useState(false);
  const [parle, setParle] = useState(false);
  const voix = useSyncExternalStore(rien, () => "speechSynthesis" in window, () => false);
  const lignes = phrases(bon);

  useEffect(() => () => window.speechSynthesis?.cancel(), []);

  function ecouter() {
    window.speechSynthesis.cancel();
    if (parle) {
      setParle(false);
      return;
    }
    const u = new SpeechSynthesisUtterance([...lignes, "C'est bien ça ?"].join(" "));
    u.lang = "fr-FR";
    u.rate = 0.95;
    u.onend = u.onerror = () => setParle(false);
    setParle(true);
    window.speechSynthesis.speak(u);
  }

  return (
    <section aria-label="Voici ce que j'ai compris" className="rounded-carte border-[1.5px] border-encre bg-carte p-4">
      <div className="flex items-start justify-between gap-3">
        <h2 className="pt-2 text-[17px] font-semibold leading-snug">Voici ce que j&apos;ai compris</h2>
        {voix && (
          <button
            type="button"
            onClick={ecouter}
            className="inline-flex min-h-12 shrink-0 items-center gap-2 rounded-full border border-encre px-4 text-[15px] font-semibold"
          >
            {parle ? <Square className="size-4 fill-current" aria-hidden /> : <Volume2 className="size-5" aria-hidden />}
            {parle ? "Arrêter" : "Écouter"}
          </button>
        )}
      </div>
      <ul className="mt-2 space-y-1.5 text-[17px] leading-snug">
        {lignes.map((l) => (
          <li key={l}>{l}</li>
        ))}
      </ul>
      {confirme ? (
        <div className="mt-4 rounded-lg bg-fait/10 p-4">
          <p role="status" className="flex items-center gap-2 text-[17px] font-semibold text-fait">
            <Check className="size-5" aria-hidden />
            {aValider ? "C'est envoyé au bureau" : "C'est traité, rien à ajouter"}
          </p>
          {aValider && (
            <Link href={`/bureau?bon=${encodeURIComponent(bon.id)}`} className="mt-1 inline-flex min-h-12 items-center font-semibold underline underline-offset-4">
              Voir au bureau
            </Link>
          )}
        </div>
      ) : (
        <div className="mt-4 grid grid-cols-2 gap-3">
          <button
            type="button"
            disabled={occupe}
            onClick={() => setConfirme(true)}
            className="inline-flex min-h-14 items-center justify-center gap-2 rounded-carte bg-encre text-[17px] font-semibold text-papier disabled:opacity-40"
          >
            <Check className="size-5" aria-hidden />
            Oui
          </button>
          <button
            type="button"
            disabled={occupe}
            onClick={onCorriger}
            className="inline-flex min-h-14 items-center justify-center gap-2 rounded-carte border border-encre text-[17px] font-semibold disabled:opacity-40"
          >
            <Pencil className="size-5" aria-hidden />
            Corriger
          </button>
        </div>
      )}
    </section>
  );
}
