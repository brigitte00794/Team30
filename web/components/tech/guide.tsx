"use client";

import { FileCheck, Hand, Keyboard, type LucideIcon, Mic, Volume2 } from "lucide-react";
import { useEffect, useState, useSyncExternalStore } from "react";

const CLE = "dicte.guide";
const auditeurs = new Set<() => void>();
const abonner = (f: () => void) => {
  auditeurs.add(f);
  return () => void auditeurs.delete(f);
};
let vuIci = false; // navigation privée stricte : le guide ne revient pas avant le rechargement
const dejaVu = () => {
  try {
    return vuIci || window.localStorage.getItem(CLE) === "vu";
  } catch {
    return vuIci;
  }
};
const noter = () => {
  vuIci = true;
  try {
    window.localStorage.setItem(CLE, "vu");
  } catch {}
  auditeurs.forEach((f) => f());
};

type Etape = { cible: string | null; Icone: LucideIcon; titre: string; texte: string };
const ETAPES: Etape[] = [
  { cible: "parler", Icone: Mic, titre: "Parlez", texte: "Touchez ce bouton et racontez : le client, la machine, ce que vous avez fait. Touchez « J'ai fini » à la fin." },
  { cible: "ecrire", Icone: Keyboard, titre: "Ou écrivez", texte: "Trop de bruit, ou pas envie de parler ? Écrivez la même chose ici." },
  { cible: "exemples", Icone: Hand, titre: "Pour essayer", texte: "Touchez un exemple : Dicte le traite comme un vrai bon." },
  { cible: null, Icone: FileCheck, titre: "Vérifiez, c'est tout", texte: "Dicte montre ce qu'il a compris. Touchez « Oui » ou « Corriger ». La facture et la suite partent au bureau." },
];

/** Le guide du premier lancement : il montre chaque bouton, un par un. Il se revoit avec le bouton « ? ». */
export function Guide({ ouvert, onFermer }: { ouvert: boolean; onFermer: () => void }) {
  const vu = useSyncExternalStore(abonner, dejaVu, () => true);
  if (vu && !ouvert) return null;
  return (
    <Etapes
      onFin={() => {
        window.speechSynthesis?.cancel();
        noter();
        onFermer();
      }}
    />
  );
}

/** Attend que les boutons soient à l'écran : un bouton absent (pas de micro ici) n'a pas d'étape. */
function Etapes({ onFin }: { onFin: () => void }) {
  const [etapes, setEtapes] = useState<Etape[] | null>(null);
  useEffect(() => {
    const t = requestAnimationFrame(() => setEtapes(ETAPES.filter((e) => e.cible === null || document.querySelector(`[data-guide="${e.cible}"]`))));
    return () => cancelAnimationFrame(t);
  }, []);
  return etapes && <Bulle etapes={etapes} onFin={onFin} />;
}

function Bulle({ etapes, onFin }: { etapes: Etape[]; onFin: () => void }) {
  const [i, setI] = useState(0);
  const [zone, setZone] = useState<{ x: number; y: number; l: number; h: number; hauteur: number } | null>(null);
  const { cible, Icone, titre, texte } = etapes[i];
  const derniere = i === etapes.length - 1;

  useEffect(() => {
    const el = cible ? document.querySelector(`[data-guide="${cible}"]`) : null;
    el?.scrollIntoView({ block: "nearest" });
    const mesurer = () => {
      const r = el?.getBoundingClientRect();
      const bas = document.querySelector("[data-guide-pied]")?.getBoundingClientRect().top ?? window.innerHeight;
      if (!r) return setZone(null);
      // Les exemples défilent derrière le pied de page : on n'entoure que la partie visible.
      const fin = cible === "exemples" ? Math.min(r.bottom, bas - 8) : r.bottom;
      setZone({ x: r.left - 6, y: r.top - 6, l: r.width + 12, h: fin - r.top + 12, hauteur: window.innerHeight });
    };
    const t = requestAnimationFrame(mesurer);
    window.addEventListener("resize", mesurer);
    return () => {
      cancelAnimationFrame(t);
      window.removeEventListener("resize", mesurer);
    };
  }, [cible]);

  useEffect(() => {
    const fermer = (e: KeyboardEvent) => e.key === "Escape" && onFin();
    window.addEventListener("keydown", fermer);
    return () => window.removeEventListener("keydown", fermer);
  }, [onFin]);

  function ecouter() {
    const anglais = document.documentElement.lang === "en";
    const boite = document.getElementById("guide-texte");
    const u = new SpeechSynthesisUtterance(boite?.innerText ?? "");
    u.lang = anglais ? "en-GB" : "fr-FR";
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  }

  const dessus = zone !== null && zone.y > zone.hauteur / 2; // la bulle va du côté où il y a de la place
  const place = zone === null ? { top: "28%" } : dessus ? { bottom: zone.hauteur - zone.y + 14 } : { top: zone.y + zone.h + 14 };
  const enBas = zone !== null && !dessus && zone.y + zone.h + 270 > zone.hauteur;

  return (
    <div role="dialog" aria-modal="true" aria-labelledby="guide-titre" className="fixed inset-0 z-50">
      {zone ? (
        <div className="pointer-events-none absolute rounded-[20px] border-4 border-papier shadow-[0_0_0_9999px_rgb(20_20_20/0.72)] transition-all duration-300 motion-reduce:transition-none" style={{ left: zone.x, top: zone.y, width: zone.l, height: zone.h }} />
      ) : (
        <div className="absolute inset-0 bg-encre/75" />
      )}
      <div key={i} className="arrive absolute inset-x-4 mx-auto max-w-[398px] rounded-carte bg-carte p-5 shadow-carte" style={enBas ? { bottom: 16 } : place}>
        <div id="guide-texte" aria-live="polite">
          <h2 id="guide-titre" className="flex items-center gap-2.5 font-titre text-[32px] leading-none">
            <Icone className="size-7 shrink-0 text-accent" aria-hidden />
            {titre}
          </h2>
          <p className="mt-2.5 text-[18px] leading-snug">{texte}</p>
        </div>
        <div className="mt-4 flex items-center justify-between gap-2">
          <div className="flex items-center gap-1">
            <button type="button" onClick={ecouter} aria-label="Écouter cette étape" className="grid size-12 place-items-center rounded-full border border-trait">
              <Volume2 className="size-5" aria-hidden />
            </button>
            {!derniere && (
              <button type="button" onClick={onFin} className="min-h-12 px-3 text-[15px] font-semibold text-gris">
                Passer
              </button>
            )}
          </div>
          <span className="text-sm text-gris tabular-nums">{`${i + 1}/${etapes.length}`}</span>
          <button type="button" autoFocus onClick={() => (derniere ? onFin() : setI(i + 1))} className="min-h-12 rounded-full bg-encre px-6 text-[17px] font-semibold text-papier">
            {derniere ? "C'est parti" : "Suivant"}
          </button>
        </div>
      </div>
    </div>
  );
}
