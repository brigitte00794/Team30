"use client";

import { useEffect, useSyncExternalStore } from "react";
import { enAnglais } from "@/lib/anglais";
import { retenirNumero } from "@/lib/whatsapp";

type Langue = "fr" | "en";
const CLE = "dicte.langue";
const auditeurs = new Set<() => void>();
let secours: Langue | null = null; // si le navigateur refuse le stockage

function lire(): Langue {
  if (secours) return secours;
  try {
    return localStorage.getItem(CLE) === "en" ? "en" : "fr";
  } catch {
    return "fr";
  }
}
function choisir(l: Langue) {
  try {
    localStorage.setItem(CLE, l);
  } catch {
    secours = l;
  }
  auditeurs.forEach((f) => f());
}
const abonner = (f: () => void) => {
  auditeurs.add(f);
  return () => void auditeurs.delete(f);
};

// Ne jamais traduire : les mots du technicien (la preuve), ni ce qui est en cours de saisie.
const INTOUCHABLE = "blockquote, textarea, input, script, style, [data-langue]";
const CITATION_PRESIDENTE = "« Je suis sûre qu'on facture"; // la seule citation traduite : elle est sur l'écran Direction
const ATTRIBUTS = ["placeholder", "aria-label"];

/** Traduit les textes affichés, au fil de l'eau, sans toucher au code des écrans. Rend une fonction qui remet le français. */
function traduire(racine: HTMLElement) {
  const textes = new Map<Text, { fr: string; en: string }>();
  const attributs = new Map<Element, Record<string, { fr: string; en: string }>>();

  function texte(n: Text) {
    const fr = n.data;
    if (n.parentElement?.closest(INTOUCHABLE) && !fr.startsWith(CITATION_PRESIDENTE)) return;
    if (textes.get(n)?.en === fr) return; // notre propre traduction
    const en = enAnglais(fr);
    if (en === fr) return;
    textes.set(n, { fr, en });
    n.data = en;
  }
  function element(e: Element) {
    for (const a of ATTRIBUTS) {
      const fr = e.getAttribute(a);
      if (!fr || attributs.get(e)?.[a]?.en === fr) continue;
      const en = enAnglais(fr);
      if (en === fr) continue;
      attributs.set(e, { ...attributs.get(e), [a]: { fr, en } });
      e.setAttribute(a, en);
    }
  }
  function parcourir(n: Node) {
    if (n instanceof Text) return texte(n);
    if (!(n instanceof Element)) return;
    element(n);
    n.childNodes.forEach(parcourir);
  }

  parcourir(racine);
  const observateur = new MutationObserver((changements) => {
    for (const c of changements) {
      if (c.type === "characterData") parcourir(c.target);
      else if (c.type === "attributes") element(c.target as Element);
      else c.addedNodes.forEach(parcourir);
    }
  });
  observateur.observe(racine, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRIBUTS });

  return () => {
    observateur.disconnect();
    textes.forEach(({ fr, en }, n) => {
      if (n.data === en) n.data = fr;
    });
    attributs.forEach((liste, e) => {
      for (const [a, { fr, en }] of Object.entries(liste)) if (e.getAttribute(a) === en) e.setAttribute(a, fr);
    });
  };
}

/** Bouton FR / EN : l'application reste en français pour les équipes, l'anglais sert au jury international. */
export function Langue() {
  const langue = useSyncExternalStore(abonner, lire, () => "fr" as Langue);
  // Cette barre est sur toutes les pages : elle lit aussi le réglage de démo « #wa=… » (voir lib/whatsapp.ts).
  useEffect(() => {
    retenirNumero();
    window.addEventListener("hashchange", retenirNumero);
    return () => window.removeEventListener("hashchange", retenirNumero);
  }, []);
  useEffect(() => {
    if (langue === "fr") return;
    // Au rechargement d'une page, on laisse React finir de prendre la main avant de toucher aux textes.
    let remettre = () => {};
    const attente = setTimeout(() => {
      document.documentElement.lang = "en";
      remettre = traduire(document.body);
    }, 250);
    return () => {
      clearTimeout(attente);
      remettre();
      document.documentElement.lang = "fr";
    };
  }, [langue]);

  return (
    <div data-langue role="group" aria-label="Langue / Language" className="flex justify-end gap-1 px-2">
      {(["fr", "en"] as const).map((l) => (
        <button
          key={l}
          type="button"
          lang={l}
          aria-pressed={langue === l}
          onClick={() => choisir(l)}
          className={`min-h-9 min-w-11 text-sm ${langue === l ? "font-bold underline underline-offset-4" : "text-gris"}`}
        >
          {l.toUpperCase()}
        </button>
      ))}
    </div>
  );
}
