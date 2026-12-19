// Le micro du téléphone écrit « 40 cinq minutes » pour « quarante-cinq ». On remet le nombre en ordre
// avant de lire le bon : sinon le serveur comprend 5 minutes.

const UNITES: Record<string, number> = { un: 1, une: 1, deux: 2, trois: 3, quatre: 4, cinq: 5, six: 6, sept: 7, huit: 8, neuf: 9 };
const HEURES: Record<string, number> = { six: 6, sept: 7, huit: 8, neuf: 9, dix: 10, onze: 11, douze: 12, quinze: 15, vingt: 20, "vingt-quatre": 24, "vingt quatre": 24, "quarante-huit": 48, "quarante huit": 48 };
const HEURES_EN_MOTS = new RegExp(`(?<!\\d )\\b(${Object.keys(HEURES).sort((a, b) => b.length - a.length).join("|")}) heures\\b`, "gi");
const DIZAINE = /\b([2-5]0)[\s-]+(?:et[\s-]+)?(une?|deux|trois|quatre|cinq|six|sept|huit|neuf)\b(?=\s*(?:min|mn|sur place|$|[.,]))/gi;

/** Ce que le technicien a dit, sans les erreurs d'écriture du micro. Aucune information n'est ajoutée. */
export const transcrire = (dit: string) =>
  dit
    .replace(DIZAINE, (_, d: string, u: string) => String(Number(d) + UNITES[u.toLowerCase()]))
    // « vingt-quatre heures » : le serveur lit les grands nombres d'heures en chiffres.
    .replace(HEURES_EN_MOTS, (_, n: string) => `${HEURES[n.toLowerCase()]} heures`)
    // « il me manque la pompe » : le serveur ne reconnaît que « il me manquait », et facturerait la pièce absente.
    .replace(/\b(il (?:me |nous )?|me )manque\b(?! (?:rien|plus rien|pas))/gi, "$1manquait");
