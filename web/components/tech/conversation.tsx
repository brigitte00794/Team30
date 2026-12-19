"use client";

import { ArrowUp, CalendarDays, CircleHelp, Keyboard, LoaderCircle, MapPin, Mic, Square } from "lucide-react";
import Link from "next/link";
import { type CSSProperties, useEffect, useEffectEvent, useRef, useState } from "react";
import { CarteDecision } from "@/components/carte-decision";
import { GarantieTrouvee } from "@/components/tech/garantie-trouvee";
import { Question } from "@/components/question";
import { Guide } from "@/components/tech/guide";
import { Compris } from "@/components/tech/compris";
import { TexteCite } from "@/components/texte-cite";
import { annulerBon, AUJOURDHUI, envoyerBon, repondre } from "@/lib/api";
import { type Champ, manques, phraseReponse, QUESTIONS, recit, sansDuree } from "@/lib/dialogue";
import { auteurDeLExemple, CAS_GARANTIE, EXEMPLES } from "@/lib/exemples";
import { jourCourt, trierDecisions } from "@/lib/format";
import type { Question as TypeQuestion, ReponseBon, Technicien, Visite } from "@/lib/types";
import { nomMachine } from "@/lib/preuves";
import { transcrire } from "@/lib/transcription";
import { useDictee } from "@/lib/use-dictee";

type Message = { de: "dicte" | "moi"; texte: string };
type Envoi = { texte: string; secondes: number | null };
const rang = (i: number) => ({ "--rang": i }) as CSSProperties;
/** Temps écoulé depuis le début de la dictée, lu au moment de l'envoi (jamais pendant le rendu). */
const depuis = (debut: number) => Date.now() - debut;
/** « Laurent Maillard » → « Laurent M. » : tient dans l'en-tête d'un téléphone. */
function nomCourt(nom: string) {
  const mots = nom.trim().split(/\s+/);
  return mots.length > 1 ? `${mots[0]} ${mots[mots.length - 1].charAt(0)}.` : nom;
}

/** Le bon d'une visite : le technicien parle, Dicte décide, carte par carte (spec 12, TEC-2 et TEC-3). */
export function Conversation({
  technicien,
  visite,
  onJournee,
  onCas,
  bonRejoue,
}: {
  technicien: Technicien;
  visite: Visite | null;
  onJournee: () => void;
  /** Ouvre le cas de la garantie oubliée. */
  onCas?: () => void;
  /** Un bon passé, envoyé dès l'ouverture. */
  bonRejoue?: string;
}) {
  const [texte, setTexte] = useState("");
  const [ecrire, setEcrire] = useState(false);
  const [aide, setAide] = useState(false);
  const [envoi, setEnvoi] = useState<Envoi | null>(null);
  const [reponse, setReponse] = useState<ReponseBon | null>(null);
  const [repondues, setRepondues] = useState<{ question: string; reponse: string }[]>([]);
  const [occupe, setOccupe] = useState(false);
  const [erreur, setErreur] = useState("");
  // Avant l'envoi : Dicte complète le récit, une question à la fois.
  const [messages, setMessages] = useState<Message[]>([]);
  const [morceaux, setMorceaux] = useState<string[]>([]);
  const [attendu, setAttendu] = useState<Champ | null>(null);
  const finMessages = useRef<HTMLDivElement>(null);
  const dictee = useDictee(setTexte);
  const champ = useRef<HTMLTextAreaElement>(null);
  const bulle = useRef<HTMLElement>(null);
  const blocExemples = useRef<HTMLDivElement>(null);
  const debutDictee = useRef<number | null>(null);
  const dureeDictee = useRef<number | null>(null);

  // Durée réelle de la dictée, mesurée entre le début et la fin de l'écoute.
  useEffect(() => {
    if (!dictee.ecoute && debutDictee.current !== null) {
      dureeDictee.current = Date.now() - debutDictee.current;
      debutDictee.current = null;
    }
  }, [dictee.ecoute]);

  // Le champ grandit avec le texte dicté.
  useEffect(() => {
    const z = champ.current;
    if (!z) return;
    z.style.height = "auto";
    z.style.height = `${Math.min(z.scrollHeight + 2, 180)}px`;
  }, [texte, ecrire]);

  // À l'arrivée des décisions, on remonte sur le bon dicté : les cartes tombent juste dessous.
  const decide = reponse !== null;
  useEffect(() => {
    if (!decide) return;
    const reduit = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    bulle.current?.scrollIntoView({ block: "start", behavior: reduit ? "auto" : "smooth" });
  }, [decide]);

  useEffect(() => {
    const fin = finMessages.current;
    const zone = fin?.closest("main");
    if (messages.length === 0 || !fin || !zone) return;
    // La zone change de taille quand le clavier se ferme : on garde la question et ses réponses visibles.
    const suivre = new ResizeObserver(() => (zone.scrollTop = zone.scrollHeight));
    suivre.observe(zone);
    return () => suivre.disconnect();
  }, [messages]);

  /** Ce que dit le technicien : une réponse à la question en cours, ou le début d'un bon. */
  function dire(brut: string) {
    const t = transcrire(brut.trim());
    if (!t || occupe) return;
    if (dictee.ecoute) dictee.arreter();
    setErreur("");
    let suite = [...morceaux, t];
    if (attendu === "depassement" && /tromp|erreur/i.test(t)) suite = morceaux.map(sansDuree); // on redemande le temps
    else if (attendu) {
      // Il a pu répondre à autre chose, ou à tout d'un coup : on regarde d'abord si le récit avance.
      const phrase = phraseReponse(attendu, t);
      const avance = manques(recit(suite), visite !== null).length < manques(recit(morceaux), visite !== null).length;
      if (phrase) suite = [...morceaux, phrase];
      else if (!avance) {
        setMessages((m) => [...m, { de: "moi", texte: t }, { de: "dicte", texte: QUESTIONS[attendu].relance }]);
        setTexte("");
        return;
      }
    }
    const reste = manques(recit(suite), visite !== null);
    if (reste.length === 0) {
      envoyer(recit(suite));
      return;
    }
    const premier = messages.length === 0;
    const accueil = premier ? (recit(suite) === "" ? "Bonjour ! Racontez-moi votre intervention." : "Merci. Il me manque une information.") : null;
    setMorceaux(suite);
    setAttendu(reste[0]);
    setMessages((m) => [
      ...m,
      { de: "moi", texte: t },
      ...(accueil ? [{ de: "dicte" as const, texte: accueil }] : []),
      { de: "dicte", texte: QUESTIONS[reste[0]].texte },
    ]);
    setTexte("");
  }

  async function envoyer(brut: string, auteur = technicien.id) {
    const t = transcrire(brut.trim());
    if (!t || occupe) return;
    if (dictee.ecoute) dictee.arreter();
    setTexte(t);
    setMessages([]);
    setMorceaux([]);
    setAttendu(null);
    const ms = dureeDictee.current ?? (debutDictee.current !== null ? depuis(debutDictee.current) : null);
    debutDictee.current = null;
    dureeDictee.current = null;
    setErreur("");
    setOccupe(true);
    setReponse(null);
    setRepondues([]);
    setEnvoi({ texte: t, secondes: ms === null ? null : Math.max(1, Math.round(ms / 1000)) });
    try {
      setReponse(await envoyerBon(auteur, t, visite?.planif_id));
      setTexte("");
      setEcrire(false);
    } catch (e) {
      setErreur((e as Error).message);
      setEnvoi(null); // le texte reste dans le champ : rien n'est perdu
    } finally {
      setOccupe(false);
    }
  }

  const rejoue = useRef(false);
  const rejouer = useEffectEvent(() => {
    if (!bonRejoue || rejoue.current) return;
    rejoue.current = true;
    void envoyer(bonRejoue);
  });
  useEffect(() => {
    const t = setTimeout(rejouer, 0);
    return () => clearTimeout(t);
  }, []);

  async function repondreA(q: TypeQuestion, valeur: string, libelle: string) {
    if (!reponse || occupe) return;
    setErreur("");
    setOccupe(true);
    try {
      const r = await repondre(reponse.bon.id, q.id, valeur);
      setRepondues((liste) => [...liste, { question: q.texte, reponse: libelle }]);
      setReponse(r);
    } catch (e) {
      setErreur((e as Error).message);
    } finally {
      setOccupe(false);
    }
  }

  /** Le technicien dit « ce n'est pas ça » : on retire les décisions de ce bon et il retrouve son texte. */
  async function corriger() {
    if (!reponse || occupe) return;
    setErreur("");
    setOccupe(true);
    try {
      await annulerBon(reponse.decisions);
      const t = reponse.bon.texte;
      nouveauBon();
      setTexte(t);
      ouvrirEcriture();
    } catch (e) {
      setErreur((e as Error).message);
    } finally {
      setOccupe(false);
    }
  }

  function nouveauBon() {
    setReponse(null);
    setEnvoi(null);
    setRepondues([]);
    setErreur("");
    setTexte("");
    setMessages([]);
    setMorceaux([]);
    setAttendu(null);
  }

  function basculerMicro() {
    if (dictee.ecoute) {
      dictee.arreter();
      return;
    }
    debutDictee.current = Date.now();
    dureeDictee.current = null;
    dictee.demarrer(texte);
  }

  function ouvrirEcriture() {
    setEcrire(true);
    requestAnimationFrame(() => champ.current?.focus());
  }

  // Ce qu'on sait du client : la visite du planning, puis ce que Dicte a retrouvé dans le bon.
  const bon = reponse?.bon;
  const client = bon ? (bon.client.nom ?? "Client à préciser") : (visite?.client_nom ?? "Autre intervention");
  const sousTitre = bon
    ? [
        nomMachine(bon.machine.libelle, bon.machine.marque) || "Machine à préciser",
        bon.contrat.formule ? `Contrat ${bon.contrat.formule}` : "Hors contrat",
      ].join(" · ")
    : visite
      ? [visite.machine_libelle, visite.creneau.replace("-", " – ")].filter(Boolean).join(" · ")
      : "Dites le nom du client : Dicte le retrouve.";
  // Sans client, machine ou pièce sûrs, une décision n'aurait pas de sens. La plaque, elle, peut attendre.
  const bloquantes = reponse?.questions.filter((x) => x.id !== "plaque") ?? [];
  const message = dictee.erreur || erreur;

  return (
    <div className="mx-auto flex min-h-0 w-full max-w-[430px] flex-1 flex-col sm:border-x sm:border-trait">
      <header className="flex items-center justify-between gap-3 border-b border-trait px-4 py-3">
        <div className="min-w-0">
          <Link href="/" className="font-titre text-[28px] leading-none">
            Dicte
          </Link>
          <p className="truncate text-sm text-gris">
            {jourCourt(AUJOURDHUI)} · {nomCourt(technicien.nom)}
          </p>
        </div>
        <div className="flex shrink-0 items-center gap-2">
        {!envoi && messages.length === 0 && (
          <button type="button" onClick={() => setAide(true)} aria-label="Revoir le guide" className="grid size-12 place-items-center rounded-full border border-trait bg-carte">
            <CircleHelp className="size-6" aria-hidden />
          </button>
        )}
        <button
          type="button"
          onClick={onJournee}
          className="inline-flex min-h-12 shrink-0 items-center gap-2 rounded-full border border-trait bg-carte px-4 text-[15px] font-semibold"
        >
          <CalendarDays className="size-5" aria-hidden />
          Ma journée
        </button>
        </div>
      </header>

      <div className="mx-4 mt-3 flex items-center gap-3 rounded-carte border border-trait bg-carte px-4 py-3">
        <MapPin className="size-5 shrink-0" aria-hidden />
        <div className="min-w-0">
          <p className="truncate text-[15px] font-semibold">{client}</p>
          <p className="truncate text-sm text-gris">{sousTitre}</p>
        </div>
      </div>

      <main aria-live="polite" className="relative min-h-0 flex-1 space-y-3 overflow-y-auto px-4 pb-6 pt-4">
        {messages.length > 0 && (
          <div className="space-y-2">
            {messages.map((m, i) =>
              m.de === "dicte" ? (
                <p key={i} className="arrive mr-10 w-fit rounded-[18px] rounded-bl-md border border-trait bg-carte px-4 py-3 text-[17px] leading-snug">{m.texte}</p>
              ) : (
                <blockquote key={i} className="ml-auto w-fit max-w-[80%] rounded-[18px] rounded-br-md bg-encre px-4 py-2.5 text-[17px] leading-snug text-papier">{m.texte}</blockquote>
              ),
            )}
            {attendu && QUESTIONS[attendu].choix.length > 0 && (
              <div className="flex flex-wrap gap-2 pt-1">
                {QUESTIONS[attendu].choix.map((c) => (
                  <button key={c} type="button" onClick={() => dire(c)} className="min-h-12 rounded-full border border-encre bg-carte px-4 text-[15px] font-semibold">
                    {c}
                  </button>
                ))}
              </div>
            )}
            <div ref={finMessages} />
          </div>
        )}

        {!envoi && messages.length === 0 && (
          <div className="space-y-6 pt-2">
            <div>
              <h1 className="font-titre text-[36px] leading-[1.05] text-balance">Racontez votre intervention.</h1>
              <p className="mt-2 text-[17px] leading-snug text-gris">
                Le client, la machine, ce que vous avez changé et le temps passé. Dicte prépare le reste.
              </p>
            </div>
            {visite === null && (
              <div ref={blocExemples} data-guide="exemples" className="scroll-mt-4">
                <h2 className="text-[15px] font-semibold">Pour essayer, touchez un exemple :</h2>
                <ul className="mt-2 space-y-2">
                  {onCas && (
                    <li>
                      <button type="button" disabled={occupe} onClick={onCas} className="w-full rounded-carte border-2 border-accent bg-carte p-4 text-left text-[15px] leading-snug">
                        <span className="block font-semibold">{CAS_GARANTIE.titre}</span>
                        <span data-langue className="mt-1 block text-gris">« {CAS_GARANTIE.texte} »</span>
                        <span className="mt-1 block text-sm text-gris">{CAS_GARANTIE.note}</span>
                      </button>
                    </li>
                  )}
                  {EXEMPLES.map((x) => (
                    <li key={x.texte}>
                      <button
                        type="button"
                        disabled={occupe}
                        onClick={() => envoyer(x.texte, auteurDeLExemple(x, technicien))}
                        className="w-full rounded-carte border border-trait bg-carte p-4 text-left text-[15px] leading-snug"
                      >
                        <span className="block font-semibold">{x.titre}</span>
                        <span data-langue className="mt-1 block text-gris">« {x.texte} »</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {envoi && (
          <figure ref={bulle} className="ml-8 scroll-mt-3 rounded-[18px] rounded-br-md bg-encre px-4 py-3 text-papier">
            <figcaption className="flex items-center gap-1.5 text-sm text-papier/75">
              <Mic className="size-4" aria-hidden />
              {envoi.secondes !== null ? `Dicté en ${envoi.secondes} s` : "Votre récit"}
            </figcaption>
            <blockquote className="mt-1 text-[17px] leading-relaxed">
              « <TexteCite texte={bon?.texte ?? envoi.texte} citations={bon?.citations ?? []} /> »
            </blockquote>
          </figure>
        )}

        {occupe && !reponse && (
          <p role="status" className="flex items-center gap-2 text-[15px] text-gris">
            <LoaderCircle className="size-5 animate-spin motion-reduce:animate-none" aria-hidden />
            Dicte lit votre bon…
          </p>
        )}

        {reponse && (
          <>
            {repondues.map((r, i) => (
              <div key={i} className="space-y-2">
                <p className="mr-10 rounded-[18px] rounded-bl-md border border-trait bg-carte px-4 py-3 text-[15px]">{r.question}</p>
                <p className="ml-auto w-fit max-w-[80%] rounded-[18px] rounded-br-md bg-encre px-4 py-2.5 text-[15px] text-papier">{r.reponse}</p>
              </div>
            ))}
            {/* Tant qu'on ne sait pas chez qui, sur quoi ou avec quelle pièce, on ne montre aucune décision. */}
            {bloquantes.length === 0 && (
              <>
                <GarantieTrouvee decisions={reponse.decisions} />
                {bonRejoue && <p className="text-sm text-gris">{CAS_GARANTIE.note}</p>}
                <Compris key={reponse.bon.id} bon={reponse.bon} aValider={reponse.decisions.some((d) => d.statut === "en_attente")} occupe={occupe} onCorriger={corriger} />
                {reponse.bon.texte_en && (
                  <p lang="en" data-langue className="text-[15px] italic text-gris">
                    “{reponse.bon.texte_en}”
                  </p>
                )}
                {reponse.bon.client.ref === null ? (
                  <p className="rounded-carte border border-trait bg-carte p-4">Sans le client, je ne décide rien. Touchez « Corriger » et ajoutez son nom, ou le bureau s&apos;en chargera.</p>
                ) : (
                  <>
                    <p className="pt-2 text-sm text-gris">
                      <span className="font-titre text-lg text-encre">Dicte</span> a décidé :
                    </p>
                    <ul className="space-y-3">
                      {trierDecisions(reponse.decisions).map((d, i) => (
                        <li key={d.id} className="arrive" style={rang(i)}>
                          <CarteDecision decision={d} />
                        </li>
                      ))}
                    </ul>
                  </>
                )}
              </>
            )}
            {(bloquantes.length > 0 ? bloquantes.slice(0, 1) : reponse.questions).map((q) => (
              <div key={q.id} className="arrive" style={rang(bloquantes.length > 0 ? 0 : reponse.decisions.length)}>
                <Question question={q} occupe={occupe} surReponse={(valeur, libelle) => repondreA(q, valeur, libelle)} />
              </div>
            ))}
          </>
        )}
      </main>

      {!bonRejoue && !envoi && messages.length === 0 && <Guide ouvert={aide} onFermer={() => setAide(false)} />}

      <footer data-guide-pied className="border-t border-trait bg-papier px-4 pb-[max(12px,env(safe-area-inset-bottom))] pt-3">
        {message && (
          <p role="alert" className="mb-2 text-[15px] font-medium text-bloque">
            {message}
          </p>
        )}
        {reponse ? (
          <div className="grid grid-cols-2 gap-3">
            <button type="button" onClick={nouveauBon} disabled={occupe} className="min-h-14 rounded-carte border border-encre bg-carte text-[17px] font-semibold">
              Nouveau bon
            </button>
            <button type="button" onClick={onJournee} className="min-h-14 rounded-carte bg-encre text-[17px] font-semibold text-papier">
              Ma journée
            </button>
          </div>
        ) : (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              dire(texte);
            }}
          >
            {(ecrire || texte) && (
              <label className="mb-3 block">
                <span className="sr-only">Votre bon</span>
                <textarea
                  ref={champ}
                  value={texte}
                  onChange={(e) => setTexte(e.target.value)}
                  readOnly={dictee.ecoute || occupe}
                  rows={1}
                  maxLength={2000}
                  placeholder={dictee.ecoute ? "Je vous écoute…" : "Écrivez votre bon"}
                  className="block min-h-12 w-full resize-none rounded-carte border border-gris bg-carte px-3 py-2.5 text-[17px] leading-snug placeholder:text-gris"
                />
              </label>
            )}
            {texte.trim() && !dictee.ecoute && (
              <button type="submit" disabled={occupe} aria-label="Envoyer le bon" className="mb-3 flex min-h-14 w-full items-center justify-center gap-2 rounded-carte bg-encre text-[19px] font-semibold text-papier disabled:opacity-40">
                <ArrowUp className="size-6" aria-hidden />
                Envoyer
              </button>
            )}
            <div className="flex gap-3">
              {dictee.disponible && (
                <button
                  type="button"
                  data-guide="parler"
                  onClick={basculerMicro}
                  disabled={occupe}
                  aria-pressed={dictee.ecoute}
                  className={`flex min-h-[72px] flex-1 items-center justify-center gap-2.5 rounded-carte bg-accent text-[20px] font-semibold text-carte disabled:opacity-40 ${dictee.ecoute ? "ecoute" : ""}`}
                >
                  {dictee.ecoute ? <Square className="size-6 fill-current" aria-hidden /> : <Mic className="size-7" aria-hidden />}
                  {dictee.ecoute ? "J'ai fini" : "Parler"}
                </button>
              )}
              {!dictee.ecoute && (
                <button
                  type="button"
                  data-guide="ecrire"
                  onClick={ouvrirEcriture}
                  disabled={occupe}
                  className="flex min-h-[72px] flex-1 items-center justify-center gap-2.5 rounded-carte border-2 border-encre bg-carte text-[20px] font-semibold disabled:opacity-40"
                >
                  <Keyboard className="size-7" aria-hidden />
                  Écrire
                </button>
              )}
            </div>
            <p className="mt-2 text-center text-sm text-gris" aria-live="polite">
              {dictee.ecoute
                ? "Je vous écoute. Touchez « J'ai fini » à la fin."
                : dictee.disponible
                  ? "Parlez ou écrivez : le résultat est le même."
                  : "Pas de dictée sur ce navigateur : écrivez votre bon."}
            </p>
            {!dictee.ecoute && (
              <p className="mt-1 text-center text-xs text-gris">
                <span>Démo publique : pas de vraies données personnelles.</span>{" "}
                <Link href="/confidentialite" className="underline underline-offset-2">Confidentialité</Link>
              </p>
            )}
          </form>
        )}
      </footer>
    </div>
  );
}
