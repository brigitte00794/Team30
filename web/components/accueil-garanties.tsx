"use client";

import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { lireDetails, lireDirection } from "@/lib/api";
import { dateLongue, montant } from "@/lib/format";
import { useDonnees } from "@/lib/use-donnees";

/** Les garanties jamais demandées et encore réclamables, comptées en direct par le serveur. */
async function lire() {
  const [d, details] = await Promise.all([lireDirection(), lireDetails("garanties")]);
  return { total: d.garanties ?? null, cas: details.lignes.find((l) => l.id === "INT-IDF-2026-18888") ?? null };
}

export function AccueilGaranties() {
  const { etat } = useDonnees(lire, "garanties");
  if (etat.statut !== "pret" || !etat.donnees.total?.nb_lignes) return null; // sans chiffre du serveur, rien
  const { total, cas } = etat.donnees;
  const euros = Math.floor(total.montant_cents / 100).toLocaleString("fr-FR");
  return (
    <section aria-label="Garanties oubliées" className="arrive mt-10 rounded-carte bg-fait p-5 text-papier sm:p-6">
      <p className="text-2xl font-semibold leading-snug">{`${total.nb_lignes} garanties oubliées`}</p>
      <p className="text-2xl font-semibold leading-snug">{`${euros} € encore récupérables`}</p>
      {cas && (
        <p className="mt-2 text-[17px] leading-snug opacity-95">
          {`${cas.client_nom} : ${montant(Number(cas.montant_cents))} à réclamer avant le ${dateLongue(String(cas.date_limite))}.`}
        </p>
      )}
      <Link href="/tech?cas=garantie" className="mt-4 inline-flex min-h-12 items-center gap-2 rounded-full bg-papier px-5 font-semibold text-encre">
        Voir un vrai cas
        <ArrowRight className="size-5" aria-hidden />
      </Link>
    </section>
  );
}
