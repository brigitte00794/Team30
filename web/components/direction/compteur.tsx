"use client";

import { useEffect, useState } from "react";
import { formaterChiffre } from "@/lib/format";
import type { Chiffre } from "@/lib/types";

const DUREE = 900; // spec 15, DSN-2.3
const ralentir = (p: number) => 1 - (1 - p) ** 3;
const mouvementReduit = () =>
  typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/**
 * Fait monter un chiffre du serveur de 0 à sa valeur. Ce n'est qu'un effet d'affichage : la valeur
 * d'arrivée est celle du serveur, et le lecteur d'écran n'entend qu'elle. Mouvement réduit : valeur directe.
 */
export function Compteur({ chiffre, delai = 0 }: { chiffre: Pick<Chiffre, "valeur" | "unite" | "environ">; delai?: number }) {
  const fin = chiffre.valeur;
  const [avance, setAvance] = useState(() => (fin === null || mouvementReduit() ? 1 : 0));

  useEffect(() => {
    if (fin === null || mouvementReduit()) return;
    let image = 0;
    const depart = performance.now() + delai;
    const avancer = (maintenant: number) => {
      const p = Math.min(1, Math.max(0, (maintenant - depart) / DUREE));
      setAvance(p);
      if (p < 1) image = requestAnimationFrame(avancer);
    };
    image = requestAnimationFrame(avancer);
    return () => cancelAnimationFrame(image);
  }, [fin, delai]);

  const valeur = fin === null || avance >= 1 ? fin : Math.round(fin * ralentir(avance));
  return (
    <>
      <span aria-hidden="true">{formaterChiffre(chiffre, valeur, fin)}</span>
      <span className="sr-only">{formaterChiffre(chiffre, fin)}</span>
    </>
  );
}
