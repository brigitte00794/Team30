import type { Citation } from "./types";

/** Morceau du texte du technicien : surligné s'il porte un champ, simple texte sinon. */
export interface Segment {
  texte: string;
  champ: string | null;
}

// Comparaison tolérante (casse, apostrophe typographique) sans changer la longueur du texte :
// les positions trouvées dans la version normalisée restent valables dans le texte d'origine.
function normaliser(texte: string): string {
  return texte.replace(/[’‘]/g, "'").toLocaleLowerCase("fr-FR");
}

/**
 * Découpe le texte en segments pour surligner les citations renvoyées par l'API.
 * Une citation introuvable est ignorée ; deux citations ne se chevauchent jamais
 * (la première reçue garde sa place) ; recoller les segments redonne le texte exact.
 */
export function decouperCitations(texte: string, citations: Citation[]): Segment[] {
  const source = normaliser(texte);
  const plages: { debut: number; fin: number; champ: string }[] = [];

  for (const { champ, extrait } of citations) {
    const cherche = normaliser(extrait.trim());
    if (!cherche) continue;
    let depart = 0;
    while (depart <= source.length) {
      const debut = source.indexOf(cherche, depart);
      if (debut === -1) break;
      const fin = debut + cherche.length;
      const libre = plages.every((p) => fin <= p.debut || debut >= p.fin);
      if (libre) {
        plages.push({ debut, fin, champ });
        break;
      }
      depart = debut + 1;
    }
  }

  plages.sort((a, b) => a.debut - b.debut);
  const segments: Segment[] = [];
  let curseur = 0;
  for (const p of plages) {
    if (p.debut > curseur) segments.push({ texte: texte.slice(curseur, p.debut), champ: null });
    segments.push({ texte: texte.slice(p.debut, p.fin), champ: p.champ });
    curseur = p.fin;
  }
  if (curseur < texte.length || segments.length === 0) {
    segments.push({ texte: texte.slice(curseur), champ: null });
  }
  return segments;
}
