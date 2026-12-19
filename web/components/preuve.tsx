"use client";

import { lireDetails } from "@/lib/api";
import { montant } from "@/lib/format";
import { useDonnees } from "@/lib/use-donnees";

/** Un bon lyonnais rejoué par le serveur (GET /api/direction/lot_controle/details). */
interface BonRejoue {
  id: string;
  date: string;
  texte: string;
  facture: string | null;
  facture_reelle_cents: number;
  montant_decide_cents: number;
  ecart_cents: number;
  issue: string;
  piece_ok: boolean;
}

const TOLERANCE_CENTS = 100; // 1 €, comme le serveur (mesure.py)
const CAS_PARLANT = "LY25-0119"; // pièce écrite sur le bon, absente de la facture

async function lire() {
  const details = await lireDetails("lot_controle");
  return details.lignes as unknown as BonRejoue[];
}

function mediane(valeurs: number[]): number {
  if (!valeurs.length) return 0;
  const v = [...valeurs].sort((a, b) => a - b);
  const m = Math.floor(v.length / 2);
  return v.length % 2 ? v[m] : Math.floor((v[m - 1] + v[m]) / 2);
}

function Chiffre({ valeur, libelle }: { valeur: string; libelle: string }) {
  return (
    <div className="border-t border-encre pt-3">
      <p className="font-titre text-5xl leading-none" data-langue>{valeur}</p>
      <p className="mt-2 text-gris">{libelle}</p>
    </div>
  );
}

function Bon({ b }: { b: BonRejoue }) {
  const exact = Math.abs(b.ecart_cents) <= TOLERANCE_CENTS;
  return (
    <li className="border-b border-trait py-5">
      <p className="flex flex-wrap items-baseline justify-between gap-x-4 text-sm text-gris">
        <span data-langue>{`${b.id} · ${b.date}${b.facture ? ` · ${b.facture}` : ""}`}</span>
        <span className={exact ? "font-semibold text-encre" : "font-semibold"}>
          {exact ? "Même montant" : b.issue === "valide" ? "Écart, passé seul" : "Écart, envoyé au bureau"}
        </span>
      </p>
      <blockquote className="mt-2 text-[17px] leading-snug">{b.texte}</blockquote>
      <dl className="mt-3 grid grid-cols-2 gap-3 text-[15px]">
        <div>
          <dt className="text-gris">Facture réelle (EBP)</dt>
          <dd className="font-semibold" data-langue>{montant(b.facture_reelle_cents)}</dd>
        </div>
        <div>
          <dt className="text-gris">Calcul de Dicte</dt>
          <dd className="font-semibold" data-langue>{montant(b.montant_decide_cents)}</dd>
        </div>
      </dl>
    </li>
  );
}

export function Preuve() {
  const { etat, recharger } = useDonnees(lire, "lot_controle");

  if (etat.statut === "chargement") return <p className="mt-10 text-gris">Le serveur rejoue les 50 bons…</p>;
  if (etat.statut === "erreur")
    return (
      <div className="mt-10">
        <p>{etat.message}</p>
        <button type="button" onClick={recharger} className="mt-4 min-h-12 rounded-full bg-encre px-5 font-semibold text-papier">
          Réessayer
        </button>
      </div>
    );

  const bons = etat.donnees;
  const exacts = bons.filter((b) => Math.abs(b.ecart_cents) <= TOLERANCE_CENTS);
  const ecarts = bons.filter((b) => Math.abs(b.ecart_cents) > TOLERANCE_CENTS);
  const ecartMedian = mediane(bons.map((b) => Math.abs(b.ecart_cents)));
  const piecesOk = bons.filter((b) => b.piece_ok).length;
  const auBureau = ecarts.filter((b) => b.issue !== "valide").length;
  const cas = bons.find((b) => b.id === CAS_PARLANT);

  return (
    <>
      <div className="mt-10 grid gap-6 sm:grid-cols-3">
        <Chiffre valeur={`${exacts.length} / ${bons.length}`} libelle="au même montant que la vraie facture, à 1 € près" />
        <Chiffre valeur={montant(ecartMedian)} libelle="d'écart médian avec la vraie facture" />
        <Chiffre valeur={`${piecesOk} / ${bons.length}`} libelle="pièces identifiées comme sur le bon" />
      </div>

      {cas && (
        <section aria-label="Un écart qui vient de la facture" className="mt-10 rounded-carte bg-fait p-5 text-papier sm:p-6">
          <p className="text-xl font-semibold leading-snug">Parfois, l&apos;écart vient de la facture.</p>
          <blockquote className="mt-3 text-[17px] leading-snug opacity-95">{cas.texte}</blockquote>
          <p className="mt-3 text-[17px] leading-snug">
            <span>Facturé par Brévane :</span> <strong data-langue>{montant(cas.facture_reelle_cents)}</strong>
            <span>. Calcul de Dicte, avec la pièce :</span> <strong data-langue>{montant(cas.montant_decide_cents)}</strong>.
          </p>
        </section>
      )}

      <section aria-label="Les écarts" className="mt-12">
        <h2 className="font-titre text-4xl">Les écarts, sans rien cacher</h2>
        <p className="mt-2 text-gris">
          <span data-langue>{`${auBureau} / ${ecarts.length} `}</span>
          <span>écarts envoyés au bureau avant toute facture. Les autres sont la prochaine chose à corriger.</span>
        </p>
        <ul className="mt-4 border-t border-encre">{ecarts.map((b) => <Bon key={b.id} b={b} />)}</ul>
      </section>

      <section aria-label="Les bons au même montant" className="mt-12">
        <h2 className="font-titre text-4xl">Au même montant</h2>
        <ul className="mt-4 border-t border-encre">{exacts.map((b) => <Bon key={b.id} b={b} />)}</ul>
      </section>
    </>
  );
}
