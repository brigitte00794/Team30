"use client";

import { useState } from "react";

/** Efface ce que l'application a gardé dans ce navigateur : le technicien choisi et la langue. */
export function Effacer() {
  const [fait, setFait] = useState(false);
  return (
    <p className="mt-3">
      <button
        type="button"
        onClick={() => {
          try {
            ["dicte.technicien", "dicte.langue"].forEach((cle) => localStorage.removeItem(cle));
          } catch {
            // Stockage refusé par le navigateur : il n'y a rien à effacer.
          }
          setFait(true);
        }}
        className="min-h-12 rounded-lg border border-encre bg-carte px-5 font-semibold"
      >
        Effacer les données de cet appareil
      </button>
      {fait && <span role="status" className="ml-3 font-semibold text-fait">Effacé</span>}
    </p>
  );
}
