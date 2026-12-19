import { Fragment } from "react";
import { decouperCitations } from "@/lib/surlignage";
import type { Citation } from "@/lib/types";

const CHAMPS: Record<string, string> = {
  client: "le client",
  machine: "la machine",
  pieces: "la pièce",
  piece: "la pièce",
  duree_sur_site_min: "le temps passé",
  duree: "le temps passé",
  resultat: "le résultat",
};

/** Surligne dans le texte du technicien les mots qui ont servi à remplir le bon. */
export function TexteCite({ texte, citations }: { texte: string; citations: Citation[] }) {
  return (
    <>
      {decouperCitations(texte, citations).map((s, i) =>
        s.champ === null ? (
          <Fragment key={i}>{s.texte}</Fragment>
        ) : (
          <mark key={i} title={`Dicte y a lu ${CHAMPS[s.champ] ?? "une information"}`}>
            {s.texte}
          </mark>
        ),
      )}
    </>
  );
}
