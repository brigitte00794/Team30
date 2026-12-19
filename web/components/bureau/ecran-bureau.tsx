"use client";

import { CircleCheck, Download } from "lucide-react";
import Link from "next/link";
import { useEffect, useEffectEvent, useRef, useState, useSyncExternalStore } from "react";
import { Issue } from "@/components/issue";
import { agir, listerFile, listerTechniciens, MAQUETTE, URL_EXPORT_FACTURES } from "@/lib/api";
import { jourCourt, LIBELLE_TYPE, montant } from "@/lib/format";
import type { Action, Agence, Decision, DecisionFile, TypeDecision } from "@/lib/types";
import { useDonnees } from "@/lib/use-donnees";
import { DetailDecision, type Formulaire } from "./detail-decision";

const FILTRES: (TypeDecision | null)[] = [null, "facture", "garantie", "piece_retour", "fluides", "contrat", "devis", "message_client"];
const AGENCES: { valeur: Agence | ""; libelle: string }[] = [
  { valeur: "", libelle: "Toutes les agences" },
  { valeur: "Vénissieux", libelle: "Lyon · Vénissieux" },
  { valeur: "Gennevilliers", libelle: "Paris · Gennevilliers" },
];

function compteRendu(d: Decision, apres: Decision, action: Action): string {
  if (action.action === "approuver") return `« ${d.titre} » approuvée.`;
  if (action.action === "refuser") return `« ${d.titre} » refusée.`;
  if (d.montant_cents !== null && apres.montant_cents !== null && d.montant_cents !== apres.montant_cents) {
    return `« ${d.titre} » corrigée et recalculée : ${montant(d.montant_cents)} → ${montant(apres.montant_cents)}.`;
  }
  return `« ${d.titre} » corrigée et recalculée, montant inchangé.`;
}

/** /bureau?bon=BON-0001 : on arrive depuis le téléphone, directement sur la décision de ce bon. */
const bonDemande = () => new URLSearchParams(window.location.search).get("bon");
const rien = () => () => {};

/** L'assistante ne voit que les cas douteux, et tranche en un clic, preuve sous les yeux (spec 13). */
export function EcranBureau() {
  const [type, setType] = useState<TypeDecision | null>(null);
  const [agence, setAgence] = useState<Agence | "">("");
  const [choisie, setChoisie] = useState<string | null>(null);
  const [formulaire, setFormulaire] = useState<Formulaire>(null);
  const [occupe, setOccupe] = useState(false);
  const [annonce, setAnnonce] = useState<{ texte: string; erreur: boolean } | null>(null);
  const attente = useDonnees(() => listerFile("en_attente", type ?? undefined), `attente-${type ?? "tout"}`);
  const seules = useDonnees(() => listerFile("auto"), "auto");
  const techniciens = useDonnees(listerTechniciens, "techniciens");

  // Pendant un rechargement, on garde la file précédente (filtrée) pour que l'écran ne clignote pas.
  const recues = attente.etat.statut === "pret" ? attente.etat.donnees : (attente.derniere ?? []);
  const dansLaVue = (d: DecisionFile) => (agence === "" || d.bon.agence === agence) && (type === null || d.type === type);
  const liste = recues.filter(dansLaVue);
  const bon = useSyncExternalStore(rien, bonDemande, () => null);
  const selection = liste.find((d) => d.id === choisie) ?? liste.find((d) => d.bon_id === bon) ?? liste[0] ?? null;
  const nbSeules = seules.etat.statut === "pret" ? seules.etat.donnees.filter((d) => agence === "" || d.bon.agence === agence).length : null;
  const nomTechnicien = (id: string) =>
    (techniciens.etat.statut === "pret" ? techniciens.etat.donnees.find((t) => t.id === id)?.nom : undefined) ?? `Technicien ${id}`;

  const zoneDetail = useRef<HTMLElement>(null);

  function choisir(id: string | null) {
    setChoisie(id);
    setFormulaire(null);
  }

  // Une autre décision s'affiche : on la lit depuis le haut ; sur téléphone, on descend jusqu'à elle.
  function montrer() {
    const zone = zoneDetail.current;
    if (!zone) return;
    zone.scrollTop = 0;
    if (!window.matchMedia("(min-width: 1024px)").matches) zone.scrollIntoView({ block: "start" });
  }

  // Arrivée depuis le téléphone du technicien : dès que sa décision est chargée, on l'amène à l'écran.
  const arrivee = bon !== null && liste.some((d) => d.bon_id === bon);
  const surArrivee = useEffectEvent(montrer);
  useEffect(() => {
    if (arrivee) surArrivee();
  }, [arrivee]);

  function bouger(sens: 1 | -1) {
    if (liste.length === 0) return;
    const i = Math.max(0, liste.findIndex((d) => d.id === selection?.id));
    choisir(liste[Math.min(liste.length - 1, Math.max(0, i + sens))].id);
    montrer();
  }

  async function executer(d: DecisionFile, action: Action) {
    setOccupe(true);
    setAnnonce(null);
    try {
      const apres = await agir(d.id, action);
      const i = liste.findIndex((x) => x.id === d.id);
      choisir((liste[i + 1] ?? liste[i - 1])?.id ?? null);
      montrer();
      setAnnonce({ texte: compteRendu(d, apres, action), erreur: false });
      attente.recharger();
      seules.recharger();
    } catch (e) {
      setAnnonce({ texte: (e as Error).message, erreur: true });
    } finally {
      setOccupe(false);
    }
  }

  // Raccourcis clavier façon boîte de réception : A, R, C, J, K (BUR-2.3).
  const surTouche = useEffectEvent((e: KeyboardEvent) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const cible = e.target as HTMLElement | null;
    if (cible && (cible.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(cible.tagName))) return;
    const touche = e.key.toLowerCase();
    if (touche === "j" || touche === "k") {
      e.preventDefault();
      bouger(touche === "j" ? 1 : -1);
      return;
    }
    if (!selection || occupe) return;
    if (touche === "a" && selection.issue !== "bloque") {
      e.preventDefault();
      executer(selection, { action: "approuver" });
    } else if (touche === "r" || touche === "c") {
      e.preventDefault();
      setFormulaire(touche === "r" ? "refuser" : "corriger");
    }
  });
  useEffect(() => {
    const ecouter = (e: KeyboardEvent) => surTouche(e);
    window.addEventListener("keydown", ecouter);
    return () => window.removeEventListener("keydown", ecouter);
  }, []);

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <header className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2 border-b border-trait bg-carte px-5 py-3 lg:px-8 lg:py-4">
        <div className="flex items-baseline gap-3">
          <Link href="/" className="font-titre text-[32px] leading-none">
            Dicte
          </Link>
          <span className="text-[15px] text-gris">Bureau</span>
        </div>
        <div className="flex flex-wrap items-center gap-2 lg:gap-3">
          <span className="rounded-full bg-fait/10 px-3 py-1.5 lg:px-3.5 lg:py-2 text-sm font-semibold text-fait">
            {`${nbSeules ?? "…"} ${nbSeules === 1 ? "traitée seule" : "traitées seules"}`}
          </span>
          <span className="rounded-full bg-attente/10 px-3 py-1.5 lg:px-3.5 lg:py-2 text-sm font-semibold text-attente">
            {liste.length} à valider
          </span>
          <label>
            <span className="sr-only">Agence</span>
            <select
              value={agence}
              onChange={(e) => {
                setAgence(e.target.value as Agence | "");
                choisir(null);
              }}
              className="h-11 rounded-lg border border-trait bg-carte px-3 text-sm font-medium"
            >
              {AGENCES.map((a) => (
                <option key={a.valeur} value={a.valeur}>
                  {a.libelle}
                </option>
              ))}
            </select>
          </label>
          {MAQUETTE ? (
            <span className="text-sm text-gris">Export indisponible avec les données d&apos;exemple</span>
          ) : (
            <a href={URL_EXPORT_FACTURES} download className="hidden h-11 lg:inline-flex items-center gap-2 rounded-lg border border-encre px-4 text-sm font-semibold">
              <Download className="size-4" aria-hidden />
              Exporter les factures (CSV)
            </a>
          )}
        </div>
      </header>

      <nav aria-label="Filtrer par type" className="flex gap-2 overflow-x-auto border-b border-trait px-5 py-3 sm:flex-wrap lg:px-8">
        {FILTRES.map((f) => (
          <button
            key={f ?? "tout"}
            type="button"
            aria-pressed={type === f}
            onClick={() => {
              setType(f);
              choisir(null);
            }}
            className={`min-h-10 shrink-0 rounded-full px-4 text-sm font-semibold ${type === f ? "bg-encre text-papier" : "border border-trait bg-carte"}`}
          >
            {f ? LIBELLE_TYPE[f] : "Tout"}
          </button>
        ))}
      </nav>

      <div className="flex min-h-0 flex-1 flex-col overflow-y-auto lg:flex-row lg:overflow-hidden">
        <section aria-label="Décisions à valider" className="shrink-0 border-b border-trait lg:w-[400px] lg:overflow-y-auto lg:border-b-0 lg:border-r">
          {attente.etat.statut === "erreur" && (
            <div role="alert" className="space-y-3 p-5">
              <p className="font-medium text-bloque">{attente.etat.message}</p>
              <button type="button" onClick={attente.recharger} className="min-h-11 rounded-lg bg-encre px-4 font-semibold text-papier">
                Réessayer
              </button>
            </div>
          )}
          {attente.etat.statut === "chargement" && recues.length === 0 && <p className="p-5 text-gris">Chargement de la file…</p>}
          <ul>
            {liste.map((d) => {
              const active = d.id === selection?.id;
              return (
                <li key={d.id}>
                  <button
                    type="button"
                    onClick={() => {
                      choisir(d.id);
                      montrer();
                    }}
                    aria-current={active ? "true" : undefined}
                    className={`flex w-full flex-col gap-1 border-b border-trait px-5 py-4 text-left ${
                      active ? "bg-carte inset-ring-2 inset-ring-encre" : "hover:bg-carte/60"
                    }`}
                  >
                    <span className="flex justify-between gap-3">
                      <span className={`leading-snug ${active ? "font-bold" : "font-semibold"}`}>
                        {d.titre}
                        <span className="font-normal text-gris"> · {d.bon.client.nom ?? "client à préciser"}</span>
                      </span>
                      {d.montant_cents !== null && !(d.type === "piece_retour" && d.montant_cents === 0) && <span className="whitespace-nowrap font-bold tabular-nums">{montant(d.montant_cents)}</span>}
                    </span>
                    <Issue issue={d.issue} />
                    <span className="line-clamp-1 text-sm text-gris">{d.motif}</span>
                    <span className="text-sm text-gris">
                      {nomTechnicien(d.bon.technicien)} · {jourCourt(d.bon.date)}
                    </span>
                  </button>
                </li>
              );
            })}
          </ul>
        </section>

        <section ref={zoneDetail} aria-label="Détail de la décision" className="min-w-0 flex-1 scroll-mt-2 px-5 py-6 lg:overflow-y-auto lg:px-10">
          {annonce && (
            <p
              role="status"
              className={`mx-auto mb-5 max-w-4xl rounded-lg px-4 py-3 text-[15px] font-medium ${annonce.erreur ? "bg-bloque/10 text-bloque" : "bg-fait/10 text-fait"}`}
            >
              {annonce.texte}
            </p>
          )}
          {selection ? (
            <DetailDecision
              d={selection}
              technicien={nomTechnicien(selection.bon.technicien)}
              formulaire={formulaire}
              setFormulaire={setFormulaire}
              occupe={occupe}
              onAgir={(action) => executer(selection, action)}
            />
          ) : (
            attente.etat.statut === "pret" && (
              <div className="mx-auto mt-16 max-w-md text-center">
                <CircleCheck className="mx-auto size-10 text-fait" aria-hidden />
                <p className="mt-3 font-titre text-3xl">Rien à valider.</p>
                <p className="mt-2 text-gris">Toutes les décisions de cette vue sont traitées.</p>
              </div>
            )
          )}
        </section>
      </div>
    </div>
  );
}
