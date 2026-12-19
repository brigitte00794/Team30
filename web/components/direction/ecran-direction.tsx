"use client";

import { RefreshCw } from "lucide-react";
import Link from "next/link";
import { type CSSProperties, useState } from "react";
import { lireDirection, MAQUETTE } from "@/lib/api";
import { dateLongue, formaterChiffre } from "@/lib/format";
import type { Chiffre, ColonneDirection, Direction } from "@/lib/types";
import { useDonnees } from "@/lib/use-donnees";
import { Compteur } from "./compteur";
import { TiroirDetails } from "./tiroir-details";

type Ouvert = { indicateur: string; titre: string; valeur: string };
const rang = (i: number) => ({ "--rang": i }) as CSSProperties;
const majuscule = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);

/** Trois réponses à la présidente, un gros chiffre chacune, et la preuve au clic (spec 14). */
export function EcranDirection() {
  const direction = useDonnees(lireDirection, "direction");
  const [ouvert, setOuvert] = useState<Ouvert | null>(null);
  const d = direction.etat.statut === "pret" ? direction.etat.donnees : direction.derniere;
  const recharge = direction.etat.statut === "chargement" && d !== undefined;
  const ouvrir = (c: Chiffre) =>
    setOuvert({ indicateur: c.indicateur, titre: majuscule(c.libelle), valeur: formaterChiffre(c, c.valeur) });

  return (
    <main className="min-h-0 flex-1 overflow-y-auto">
      <div className="mx-auto flex w-full max-w-[1200px] flex-col gap-7 px-5 py-8 sm:px-10 sm:py-9">
        <header className="flex flex-wrap items-center justify-between gap-3">
          <p className="text-[13px] uppercase tracking-[0.08em] text-gris">
            <Link href="/" className="font-semibold text-encre">
              Dicte
            </Link>{" "}
            · Direction · Brévane Froid &amp; Cuisine
          </p>
          {d && (
            <button
              type="button"
              onClick={direction.recharger}
              disabled={recharge}
              className="inline-flex min-h-11 items-center gap-2 rounded-lg border border-trait bg-carte px-3.5 text-sm font-semibold disabled:opacity-60"
            >
              <RefreshCw className={`size-4 ${recharge ? "animate-spin motion-reduce:animate-none" : ""}`} aria-hidden />
              Actualiser
            </button>
          )}
        </header>

        <h1 className="sr-only">Direction : où l&apos;entreprise perd de l&apos;argent, et ce qu&apos;on change</h1>
        <figure className="space-y-3">
          <blockquote className="max-w-4xl font-titre text-[40px] leading-[1.05] text-balance sm:text-[48px]">
            « Je suis sûre qu&apos;on facture tout ce qu&apos;on fait. »
          </blockquote>
          <figcaption className="text-base text-gris">
            La présidente, en entretien le 16 novembre 2026.
            {d && ` Ce que disent les exports au ${dateLongue(d.date_donnees)} :`}
          </figcaption>
        </figure>

        {direction.etat.statut === "erreur" && !d && (
          <div role="alert" className="space-y-3">
            <p className="font-medium text-bloque">{direction.etat.message}</p>
            <button type="button" onClick={direction.recharger} className="min-h-11 rounded-lg bg-encre px-4 font-semibold text-papier">
              Réessayer
            </button>
          </div>
        )}
        {direction.etat.statut === "chargement" && !d && <p className="text-gris">Chargement des chiffres…</p>}

        {d && <Tableau direction={d} onOuvrir={ouvrir} />}
      </div>

      {ouvert && <TiroirDetails key={ouvert.indicateur} {...ouvert} onFermer={() => setOuvert(null)} />}
    </main>
  );
}

function Tableau({ direction, onOuvrir }: { direction: Direction; onOuvrir: (c: Chiffre) => void }) {
  const lot = direction.lot_controle;
  return (
    <>
      <div className="flex flex-wrap gap-5">
        {direction.colonnes.map((colonne, i) => (
          <Colonne
            key={colonne.titre}
            colonne={colonne}
            rangColonne={i}
            sombre={i === direction.colonnes.length - 1}
            onOuvrir={onOuvrir}
          />
        ))}
      </div>

      <section
        aria-label="Lot de contrôle"
        className="arrive flex flex-wrap items-center justify-between gap-3 rounded-carte border border-dashed border-[#cfc8b8] px-5 py-4"
        style={rang(direction.colonnes.length)}
      >
        {lot.exacts_pct !== null ? (
          <>
            <p className="text-[15px] leading-snug">
              <strong>Lot de contrôle</strong> · {lot.bons} bons lyonnais réels rejoués : montant retrouvé à 1 € près dans{" "}
              <strong className="tabular-nums">
                <Compteur chiffre={{ valeur: lot.exacts_pct, unite: "pourcent" }} delai={450} />
              </strong>{" "}
              des cas. <span className="text-gris">Mode : {lot.mode === "modele" ? "modèle" : "règles, sans modèle"}.</span>
            </p>
            <button
              type="button"
              onClick={() =>
                onOuvrir({
                  indicateur: lot.indicateur,
                  libelle: "Lot de contrôle : les écarts",
                  valeur: lot.exacts_pct,
                  unite: "pourcent",
                })
              }
              className="min-h-11 text-[15px] font-semibold underline underline-offset-4"
            >
              Voir les écarts
            </button>
          </>
        ) : (
          <p className="text-[15px] leading-snug">
            <strong>Lot de contrôle</strong> · {lot.bons} bons lyonnais réels à rejouer : Dicte doit retrouver le montant facturé
            à 1 € près. <span className="text-gris">Pas encore mesuré.</span>
          </p>
        )}
      </section>

      <p className="text-[13px] text-gris">
        {MAQUETTE
          ? "Maquette : chiffres repris de la maquette d'écran, en attendant le calcul du serveur."
          : `Premier passage sur les exports au ${dateLongue(direction.date_donnees)}. Chaque chiffre est calculé par le serveur à partir des exports : touchez-le pour voir ses lignes sources.`}
      </p>
    </>
  );
}

function Colonne({
  colonne,
  rangColonne,
  sombre,
  onOuvrir,
}: {
  colonne: ColonneDirection;
  rangColonne: number;
  sombre: boolean;
  onOuvrir: (c: Chiffre) => void;
}) {
  const delai = rangColonne * 150;
  return (
    <section
      aria-label={colonne.titre}
      className={`arrive flex flex-[1_1_320px] flex-col gap-3.5 rounded-carte p-6 ${
        sombre ? "bg-encre text-papier [--anneau:var(--color-papier)]" : "border border-trait bg-carte"
      }`}
      style={rang(rangColonne)}
    >
      <h2 className="text-sm font-semibold">{colonne.titre}</h2>
      <Valeur
        grand
        chiffre={colonne.principal}
        delai={delai}
        onOuvrir={onOuvrir}
        className={`self-start text-[56px] font-bold leading-none tracking-[-0.02em] sm:text-[60px] ${rangColonne === 0 ? "text-accent" : ""}`}
      />
      <p className="text-[15px] leading-[1.4]">
        {colonne.phrase}
        {colonne.principal.valeur === null && <span className={sombre ? "opacity-75" : "text-gris"}> Pas encore calculé.</span>}
      </p>
      <ul className={`mt-auto flex flex-col gap-2 border-t pt-3 text-sm ${sombre ? "border-[#3a3a3a]" : "border-[#efece5]"}`}>
        {colonne.secondaires.map((s) => (
          <li key={s.indicateur} className="flex items-baseline justify-between gap-3">
            <span className={sombre ? "opacity-75" : "text-gris"}>{s.libelle}</span>
            <Valeur
              chiffre={s}
              delai={delai}
              onOuvrir={onOuvrir}
              className="whitespace-nowrap font-semibold"
            />
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Un chiffre calculé s'ouvre sur ses lignes sources ; un chiffre pas encore calculé reste un tiret pâle. */
function Valeur({
  chiffre,
  delai,
  onOuvrir,
  className,
  grand = false,
}: {
  chiffre: Chiffre;
  delai: number;
  onOuvrir: (c: Chiffre) => void;
  className: string;
  grand?: boolean;
}) {
  if (chiffre.valeur === null) {
    return (
      <span className={`opacity-40 ${className}`} title="Pas encore calculé">
        <span aria-hidden="true">—</span>
        <span className="sr-only">pas encore calculé</span>
      </span>
    );
  }
  return (
    <button
      type="button"
      onClick={() => onOuvrir(chiffre)}
      className={`text-left tabular-nums ${
        grand ? "decoration-2 underline-offset-[6px] hover:underline" : "underline decoration-dotted underline-offset-4"
      } ${className}`}
    >
      <Compteur chiffre={chiffre} delai={delai} />
      <span className="sr-only"> : voir les lignes sources</span>
    </button>
  );
}
