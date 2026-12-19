// Le micro du téléphone écrit « 40 cinq minutes » pour « quarante-cinq ». On remet le nombre en ordre
// avant de lire le bon : sinon le serveur comprend 5 minutes.

const UNITES: Record<string, number> = { un: 1, une: 1, deux: 2, trois: 3, quatre: 4, cinq: 5, six: 6, sept: 7, huit: 8, neuf: 9 };
const DIZAINE = /\b([2-5]0)[\s-]+(?:et[\s-]+)?(une?|deux|trois|quatre|cinq|six|sept|huit|neuf)\b(?=\s*(?:min|mn|sur place|$|[.,]))/gi;

/** Ce que le technicien a dit, sans les erreurs d'écriture du micro. Aucune information n'est ajoutée. */
export const transcrire = (dit: string) =>
  dit
    .replace(DIZAINE, (_, d: string, u: string) => String(Number(d) + UNITES[u.toLowerCase()]))
    // « il me manque la pompe » : le serveur ne reconnaît que « il me manquait », et facturerait la pièce absente.
    .replace(/\b(il (?:me |nous )?|me )manque\b(?! (?:rien|plus rien|pas))/gi, "$1manquait");
