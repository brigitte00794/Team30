"use client";

import { Check, Pencil, X } from "lucide-react";
import { useState } from "react";
import { Brouillon, CitationClause, Lignes } from "@/components/carte-decision";
import { Issue } from "@/components/issue";
import { TexteCite } from "@/components/texte-cite";
import { duree, jourCourt, montant } from "@/lib/format";
import { clausesEnPlus, lirePreuve, nomMachine } from "@/lib/preuves";
import type { Action, Bon, ChampCorrige, DecisionFile } from "@/lib/types";

export type Formulaire = null | "refuser" | "corriger";

/** Une décision en attente, avec tout ce qu'il faut pour trancher en dix secondes (spec 13, BUR-2). */
export function DetailDecision({
  d,
  technicien,
  formulaire,
  setFormulaire,
  occupe,
  onAgir,
}: {
  d: DecisionFile;
  technicien: string;
  formulaire: Formulaire;
  setFormulaire: (f: Formulaire) => void;
  occupe: boolean;
  onAgir: (action: Action) => void;
}) {
  const bloquee = d.issue === "bloque";
  const clauses = clausesEnPlus(d.clauses, d.lignes);
  const preuves = d.preuves.map(lirePreuve).filter((p) => p !== null);
  return (
    <article className="mx-auto max-w-4xl space-y-6">
      <section>
        <h2 className="text-sm font-semibold text-gris">Ce que le technicien a dit</h2>
        <blockquote className="mt-2 text-xl leading-relaxed text-pretty">
          « <TexteCite texte={d.bon.texte} citations={d.bon.citations} /> »
        </blockquote>
        {d.bon.texte_en && (
          <p lang="en" data-langue className="mt-2 text-lg italic text-gris">
            “{d.bon.texte_en}”
          </p>
        )}
        <p className="mt-2 text-sm text-gris">
          {[
            technicien,
            jourCourt(d.bon.date),
            d.bon.duree_sur_site_min !== null ? `${duree(d.bon.duree_sur_site_min)} sur place` : null,
            d.bon.agence,
          ]
            .filter(Boolean)
            .join(" · ")}
        </p>
      </section>

      <section aria-label="Ce que Dicte a retrouvé" className="grid gap-3 md:grid-cols-3">
        <Objet
          titre="Client"
          confiance={d.bon.client.confiance}
          principal={d.bon.client.nom ?? "Non retrouvé"}
          detail={[d.bon.client.ref, d.bon.contrat.formule ? `contrat ${d.bon.contrat.formule}` : "hors contrat"].filter(Boolean).join(" · ")}
        />
        <Objet
          titre="Machine"
          confiance={d.bon.machine.confiance}
          principal={nomMachine(d.bon.machine.libelle, d.bon.machine.marque) || "Non retrouvée"}
          detail={d.bon.machine.id ?? ""}
        />
        <Objet
          titre="Pièces"
          principal={d.bon.pieces.map((p) => p.ref ?? p.libelle).join(", ") || "Aucune"}
          detail={d.bon.pieces.map((p) => p.libelle).join(" · ")}
        />
      </section>

      <section className="rounded-carte border border-trait bg-carte p-6 shadow-carte">
        <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
          <h2 className="font-titre text-[32px] leading-tight">{d.titre}</h2>
          {d.montant_cents !== null && !(d.type === "piece_retour" && d.montant_cents === 0) && (
            <p className="text-[32px] font-bold tabular-nums">
              {montant(d.montant_cents)} <span className="text-sm font-medium text-gris">HT</span>
            </p>
          )}
        </div>
        <p className="mt-1">
          <Issue issue={d.issue} />
        </p>
        {d.lignes.length > 0 && (
          <div className="mt-4">
            <Lignes lignes={d.lignes} />
          </div>
        )}
        {clauses.length > 0 && (
          <div className="mt-3 space-y-1">
            {clauses.map((c) => (
              <CitationClause key={c.document + c.texte} clause={c} />
            ))}
          </div>
        )}
        {preuves.length > 0 && (
          <ul className="mt-3 space-y-1 text-sm text-gris">
            {preuves.map((p) => (
              <li key={p}>{p}</li>
            ))}
          </ul>
        )}
        <p
          className={`mt-4 rounded-lg px-4 py-3 text-[15px] leading-snug ${
            bloquee ? "bg-bloque/10 text-bloque" : d.issue === "a_valider" ? "bg-attente/10 text-attente" : "bg-fait/10 text-fait"
          }`}
        >
          <strong>{bloquee ? "Bloqué" : d.issue === "a_valider" ? "Pourquoi en attente" : "Traité seul"} : </strong>
          {d.motif}
        </p>
      </section>

      {d.brouillon && (
        <section className="overflow-hidden rounded-carte border border-trait bg-carte [&>div]:border-t-0">
          <Brouillon texte={d.brouillon} whatsapp={d.type === "message_client"} />
        </section>
      )}

      <section aria-label="Décider" className="space-y-3">
        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            disabled={occupe || bloquee}
            onClick={() => onAgir({ action: "approuver" })}
            className="inline-flex min-h-12 items-center gap-2 rounded-lg bg-encre px-5 font-semibold text-papier disabled:opacity-40"
          >
            <Check className="size-5" aria-hidden />
            Approuver <kbd className="ml-1 hidden font-sans lg:inline text-sm opacity-60">A</kbd>
          </button>
          <button
            type="button"
            disabled={occupe}
            onClick={() => setFormulaire("corriger")}
            className="inline-flex min-h-12 items-center gap-2 rounded-lg border border-trait bg-carte px-5 font-semibold disabled:opacity-40"
          >
            <Pencil className="size-5" aria-hidden />
            Corriger <kbd className="ml-1 hidden font-sans lg:inline text-sm text-gris">C</kbd>
          </button>
          <button
            type="button"
            disabled={occupe}
            onClick={() => setFormulaire("refuser")}
            className="inline-flex min-h-12 items-center gap-2 rounded-lg border border-trait bg-carte px-5 font-semibold disabled:opacity-40"
          >
            <X className="size-5" aria-hidden />
            Refuser <kbd className="ml-1 hidden font-sans lg:inline text-sm text-gris">R</kbd>
          </button>
          <span className="hidden text-sm text-gris lg:inline">J / K : décision suivante / précédente</span>
        </div>
        {bloquee && (
          <p className="text-[15px] text-bloque">Impossible d&apos;approuver tant que la cause du blocage reste vraie : corrigez le bon ou refusez.</p>
        )}
        {formulaire === "refuser" && (
          <FormRefus key={d.id} occupe={occupe} onAnnuler={() => setFormulaire(null)} onEnvoyer={(motif) => onAgir({ action: "refuser", motif })} />
        )}
        {formulaire === "corriger" && (
          <FormCorrection
            key={d.id}
            bon={d.bon}
            occupe={occupe}
            onAnnuler={() => setFormulaire(null)}
            onEnvoyer={(champs) => onAgir({ action: "corriger", champs })}
          />
        )}
      </section>
    </article>
  );
}

function Objet({ titre, principal, detail, confiance }: { titre: string; principal: string; detail: string; confiance?: number }) {
  return (
    <div className="rounded-carte border border-trait bg-carte px-4 py-3">
      <p className="text-sm text-gris">
        {titre}
        {confiance !== undefined && confiance > 0 && ` · confiance ${Math.round(confiance * 100)} %`}
      </p>
      <p className="mt-0.5 font-semibold leading-snug">{principal}</p>
      {detail && <p className="text-sm text-gris">{detail}</p>}
    </div>
  );
}

function FormRefus({ occupe, onAnnuler, onEnvoyer }: { occupe: boolean; onAnnuler: () => void; onEnvoyer: (motif: string) => void }) {
  const [motif, setMotif] = useState("");
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        if (motif.trim()) onEnvoyer(motif.trim());
      }}
      className="space-y-3 rounded-carte border border-trait bg-carte p-5"
    >
      <label className="block">
        <span className="font-semibold">Motif du refus</span> <span className="text-gris">(obligatoire)</span>
        <textarea
          autoFocus
          required
          value={motif}
          onChange={(e) => setMotif(e.target.value)}
          rows={3}
          className="mt-2 block w-full rounded-lg border border-gris bg-carte p-3"
        />
      </label>
      <div className="flex flex-wrap gap-3">
        <button type="submit" disabled={occupe || !motif.trim()} className="min-h-12 rounded-lg bg-bloque px-5 font-semibold text-carte disabled:opacity-40">
          Refuser la décision
        </button>
        <button type="button" onClick={onAnnuler} className="min-h-12 rounded-lg border border-trait px-5 font-semibold">
          Annuler
        </button>
      </div>
    </form>
  );
}

const CHAMPS: [ChampCorrige, string, string][] = [
  ["client", "Client", "Référence du client"],
  ["machine", "Machine", "Numéro de la machine (EQ-…)"],
  ["piece", "Pièce", "Référence de la pièce"],
  ["duree", "Temps sur place", "En minutes"],
];

function FormCorrection({
  bon,
  occupe,
  onAnnuler,
  onEnvoyer,
}: {
  bon: Bon;
  occupe: boolean;
  onAnnuler: () => void;
  onEnvoyer: (champs: Partial<Record<ChampCorrige, string>>) => void;
}) {
  const initial: Record<ChampCorrige, string> = {
    client: bon.client.ref ?? "",
    machine: bon.machine.id ?? "",
    piece: bon.pieces[0]?.ref ?? "",
    duree: bon.duree_sur_site_min?.toString() ?? "",
  };
  const [champs, setChamps] = useState(initial);
  // Seuls les champs modifiés partent au serveur, qui recalcule toutes les décisions du bon.
  const modifies = Object.fromEntries(
    CHAMPS.map(([cle]) => [cle, champs[cle].trim()]).filter(([cle, valeur]) => valeur !== initial[cle as ChampCorrige]),
  ) as Partial<Record<ChampCorrige, string>>;
  const rien = Object.keys(modifies).length === 0;
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        if (!rien) onEnvoyer(modifies);
      }}
      className="space-y-4 rounded-carte border border-trait bg-carte p-5"
    >
      <p className="font-semibold">Corriger le bon : Dicte recalcule toutes ses décisions.</p>
      <div className="grid gap-3 sm:grid-cols-2">
        {CHAMPS.map(([cle, libelle, aide]) => (
          <label key={cle} className="block text-sm font-semibold">
            {libelle}
            <input
              value={champs[cle]}
              onChange={(e) => setChamps({ ...champs, [cle]: e.target.value })}
              inputMode={cle === "duree" ? "numeric" : undefined}
              autoComplete="off"
              className="mt-1 block h-11 w-full rounded-lg border border-gris bg-carte px-3 text-base font-normal"
            />
            <span className="mt-1 block text-xs font-normal text-gris">{aide}</span>
          </label>
        ))}
      </div>
      <div className="flex flex-wrap gap-3">
        <button type="submit" disabled={occupe || rien} className="min-h-12 rounded-lg bg-encre px-5 font-semibold text-papier disabled:opacity-40">
          Envoyer la correction
        </button>
        <button type="button" onClick={onAnnuler} className="min-h-12 rounded-lg border border-trait px-5 font-semibold">
          Annuler
        </button>
      </div>
    </form>
  );
}
