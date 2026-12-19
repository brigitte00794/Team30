"use client";

import { X } from "lucide-react";
import { useId, useLayoutEffect, useRef } from "react";
import { lireDetails, MAQUETTE } from "@/lib/api";
import { dateLongue, montant } from "@/lib/format";
import type { DetailsIndicateur } from "@/lib/types";
import { useDonnees } from "@/lib/use-donnees";

type Colonne = DetailsIndicateur["colonnes"][number];
type Valeur = DetailsIndicateur["lignes"][number][string];

const nombre = new Intl.NumberFormat("fr-FR");

function cellule(type: Colonne["type"], v: Valeur | undefined): string {
  if (v === null || v === undefined || v === "") return "—";
  if (type === "cents" && typeof v === "number") return montant(v);
  if (type === "nombre" && typeof v === "number") return nombre.format(v);
  if (type === "date" && typeof v === "string") return dateLongue(v);
  return String(v);
}

/** Preuve au clic (spec 14, DIR-2.1) : les lignes sources d'un chiffre, triées par montant. */
export function TiroirDetails({
  indicateur,
  titre,
  valeur,
  onFermer,
}: {
  indicateur: string;
  titre: string;
  valeur: string;
  onFermer: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  const idTitre = useId();
  const details = useDonnees(() => lireDetails(indicateur), `details-${indicateur}`);

  // Ouvert au montage, refermé au démontage, y compris quand Next.js masque la page.
  useLayoutEffect(() => {
    const boite = ref.current;
    if (!boite) return;
    boite.showModal();
    return () => boite.close();
  }, []);

  return (
    <dialog
      ref={ref}
      aria-labelledby={idTitre}
      // En mode strict, React démonte puis remonte l'effet : l'événement « close » du faux démontage
      // arrive alors que la boîte est déjà rouverte. On ne ferme que si elle est vraiment fermée.
      onClose={() => {
        if (!ref.current?.open) onFermer();
      }}
      onClick={(e) => {
        if (e.target === e.currentTarget) e.currentTarget.close(); // clic sur le fond
      }}
      className="arrive fixed inset-y-0 right-0 left-auto m-0 h-dvh max-h-dvh w-full max-w-2xl bg-papier p-0 text-encre shadow-carte backdrop:bg-encre/40"
    >
      <div className="flex h-full flex-col">
        <header className="flex items-start justify-between gap-4 border-b border-trait px-6 py-5">
          <div>
            <p className="text-sm text-gris">Lignes sources</p>
            <h2 id={idTitre} className="font-titre text-3xl leading-tight">
              {titre}
            </h2>
            <p className="mt-1 text-2xl font-bold tabular-nums">{valeur}</p>
          </div>
          <button
            type="button"
            onClick={() => ref.current?.close()}
            aria-label="Fermer"
            className="grid size-11 shrink-0 place-items-center rounded-full border border-trait bg-carte"
          >
            <X className="size-5" aria-hidden />
          </button>
        </header>
        <div className="min-h-0 flex-1 overflow-auto px-6 py-5">
          {details.etat.statut === "chargement" && <p className="text-gris">Chargement des lignes…</p>}
          {details.etat.statut === "erreur" && (
            <div role="alert" className="space-y-3">
              <p className="font-medium text-bloque">{details.etat.message}</p>
              <button type="button" onClick={details.recharger} className="min-h-11 rounded-lg bg-encre px-4 font-semibold text-papier">
                Réessayer
              </button>
            </div>
          )}
          {details.etat.statut === "pret" && <Tableau details={details.etat.donnees} />}
        </div>
      </div>
    </dialog>
  );
}

function Tableau({ details }: { details: DetailsIndicateur }) {
  if (details.lignes.length === 0) {
    return (
      <p className="text-gris">
        Aucune ligne à afficher.
        {MAQUETTE && " En maquette, les lignes sources ne sont pas chargées : elles viendront du serveur."}
      </p>
    );
  }
  // Ordre d'affichage seulement : la plus grosse somme en haut.
  const cle = details.colonnes.find((c) => c.type === "cents")?.cle;
  const somme = (l: DetailsIndicateur["lignes"][number]) => (cle && typeof l[cle] === "number" ? (l[cle] as number) : -Infinity);
  const lignes = cle ? [...details.lignes].sort((a, b) => (somme(a) === somme(b) ? 0 : somme(b) > somme(a) ? 1 : -1)) : details.lignes;
  const aDroite = (c: Colonne) => c.type === "cents" || c.type === "nombre";
  return (
    <>
      <p className="mb-3 text-sm text-gris">
        {nombre.format(lignes.length)} ligne{lignes.length > 1 ? "s" : ""}
        {cle ? ", la plus grosse somme en haut" : ""}
      </p>
      <table className="w-full border-collapse text-[15px]">
        <thead>
          <tr className="border-b border-encre text-left text-sm">
            {details.colonnes.map((c) => (
              <th key={c.cle} scope="col" className={`py-2 pr-4 font-semibold last:pr-0 ${aDroite(c) ? "text-right" : ""}`}>
                {c.libelle}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {lignes.map((l, i) => (
            <tr key={i} className="border-b border-trait">
              {details.colonnes.map((c) => (
                <td key={c.cle} className={`py-2.5 pr-4 align-top last:pr-0 ${aDroite(c) ? "text-right tabular-nums whitespace-nowrap" : ""}`}>
                  {cellule(c.type, l[c.cle])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
