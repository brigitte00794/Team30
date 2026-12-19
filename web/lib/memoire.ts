"use client";

import { useCallback, useMemo, useSyncExternalStore } from "react";
import type { Technicien } from "./types";

// Le téléphone se souvient du technicien : il ouvre l'application directement sur sa journée.
const CLE = "dicte.technicien";
const auditeurs = new Set<() => void>();

function abonner(prevenir: () => void) {
  auditeurs.add(prevenir);
  window.addEventListener("storage", prevenir);
  return () => {
    auditeurs.delete(prevenir);
    window.removeEventListener("storage", prevenir);
  };
}

// Utilisé seulement si le navigateur refuse le stockage (navigation privée stricte) : le choix tient
// alors jusqu'au rechargement de la page.
let secours: string | null | undefined;

function lire(): string | null {
  if (secours !== undefined) return secours;
  try {
    return window.localStorage.getItem(CLE);
  } catch {
    return null;
  }
}

/** `undefined` pendant le rendu serveur, `null` tant que personne n'est choisi. */
export function useTechnicienMemorise(): [Technicien | null | undefined, (t: Technicien | null) => void] {
  const brut = useSyncExternalStore(abonner, lire, () => undefined);
  const technicien = useMemo(() => {
    if (brut === undefined) return undefined;
    try {
      return brut ? (JSON.parse(brut) as Technicien) : null;
    } catch {
      return null;
    }
  }, [brut]);

  const changer = useCallback((t: Technicien | null) => {
    try {
      if (t) window.localStorage.setItem(CLE, JSON.stringify(t));
      else window.localStorage.removeItem(CLE);
    } catch {
      secours = t ? JSON.stringify(t) : null;
    }
    auditeurs.forEach((prevenir) => prevenir());
  }, []);

  return [technicien, changer];
}
