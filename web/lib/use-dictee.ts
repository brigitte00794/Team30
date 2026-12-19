"use client";

import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from "react";

// La reconnaissance vocale du navigateur n'est pas encore décrite dans les types TypeScript.
interface Reconnaissance {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  start(): void;
  stop(): void;
  abort(): void;
  onresult: ((e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onerror: ((e: { error: string }) => void) | null;
  onend: (() => void) | null;
}
type Constructeur = new () => Reconnaissance;

function trouver(): Constructeur | undefined {
  const w = window as unknown as { SpeechRecognition?: Constructeur; webkitSpeechRecognition?: Constructeur };
  return w.SpeechRecognition ?? w.webkitSpeechRecognition;
}

const ERREURS: Record<string, string> = {
  "not-allowed": "Le micro n'est pas autorisé. Autorisez-le dans le navigateur, ou écrivez votre bon.",
  "audio-capture": "Aucun micro trouvé. Écrivez votre bon.",
  "no-speech": "Je n'ai rien entendu. Réessayez en parlant plus près du téléphone.",
  network: "La dictée a besoin d'internet. Réessayez, ou écrivez votre bon.",
};

const rien = () => () => {};

/** Dicte en français et écrit le texte en direct, à la suite de ce qui est déjà saisi. */
export function useDictee(surTexte: (texte: string) => void) {
  const disponible = useSyncExternalStore(rien, () => Boolean(trouver()), () => true);
  const [ecoute, setEcoute] = useState(false);
  const [erreur, setErreur] = useState("");
  const rec = useRef<Reconnaissance | null>(null);

  useEffect(() => () => rec.current?.abort(), []);

  const demarrer = useCallback(
    (debut: string) => {
      const R = trouver();
      if (!R) return;
      const r = new R();
      r.lang = "fr-FR";
      r.continuous = true; // un technicien fait des pauses : c'est lui qui dit quand il a fini
      r.interimResults = true;
      r.onresult = (e) => {
        const dit = Array.from(e.results, (x) => x[0].transcript.trim()).join(" ");
        surTexte([debut.trim(), dit].filter(Boolean).join(" "));
      };
      r.onerror = (e) => {
        if (e.error !== "aborted") setErreur(ERREURS[e.error] ?? "La dictée s'est arrêtée. Réessayez, ou écrivez votre bon.");
      };
      r.onend = () => setEcoute(false);
      rec.current = r;
      setErreur("");
      setEcoute(true);
      r.start();
    },
    [surTexte],
  );

  const arreter = useCallback(() => rec.current?.stop(), []);
  return { disponible, ecoute, erreur, demarrer, arreter };
}
