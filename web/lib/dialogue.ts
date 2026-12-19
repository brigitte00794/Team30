// Avant d'envoyer un bon, Dicte vérifie qu'il y a de quoi l'écrire. « Bonjour » n'est pas un bon :
// sans ce contrôle, le serveur chercherait un client qui ressemble à ce mot et préparerait une facture.
// Les questions arrivent une par une, et les réponses complètent le récit du technicien.

export type Champ = "client" | "travail" | "duree" | "depassement" | "resultat";

const simple = (t: string) => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[’]/g, "'").toLowerCase();

const POLITESSE = /\b(?:bonjour|bonsoir|salut|coucou|hello|hey|allo|merci|s'il (?:te|vous) plait|stp|svp|ca va|comment (?:ca va|vas tu|allez vous)|oui|non|ok|d'accord|dicte|test|un deux trois)\b/g;
// Racines courtes : elles reconnaissent aussi les mots écrits au son (« chanjé », « ramplacé »).
const TRAVAIL = /chan[gj]|r[ae]mplac|repar|nett?oy|regl|pos[ee]\b|install|instal|contr?ol|entretien|resserr|soud|recharg|degivr|debouch|demont|diagnos|verifi|panne|fuit|alarme|disjonct|h\.?s\b|casse|mort|bruit|commander|manqu|devis|marche|fonctionn|refroidi|chauff|vidang|demarr|absent|personne/;
const ABSENT = /client absent|absent|y ?a(?:vait)? personne|personne sur place|porte close|ferme/;
const DUREE = /\d+\s*(?:h\b|h\d|heures?|min|mn|minutes?)|\b(?:une?|deux|trois|quatre|cinq|six)\s+(?:(?:petite|bonne|grosse)\s+)?(?:heures?|eures?|plombes?)|demie?[\s-]*heure|(?:quart|quar|cart|kart)s?\s*d'?\s*heure|\b(?:dix|quinze|vingt|trente|quarante|cinquante)(?:[\s-]cinq)?\s+minutes?/;
const EN_PANNE = /(?:march|fonctionn|tourn|demarr|refroidi|chauff|vidang)\w*\s+(?:plus|pas)\b(?!\s+encore)/g; // la panne, pas le résultat
const RESULTAT = /repar[ee]|reparti|march|fonctionn|tourne|c'?(?:est)?\s*bon|tout est (?:bon|ok)|\bok\b|\bras\b|nickel|nikel|impec|carre|remis en|regle\b|resolu|toujours (?:en panne|pas|pareil)|encore|command|manqu|pas (?:le|la|les) (?:piece|joint|pompe)|devis|repass|reven|rien fait/;
const CLIENT = /\b(?:chez|client|restaurant|resto|hotel|boulangerie|pizzeria|cafe|bar|brasserie|creperie|cantine|cuisine centrale|traiteur|boucherie|auberge|bistrot?|comptoir|fournil|snack|ehpad|ecole|college|lycee|superette|kebab|tacos)\b|\bsors d(?:u|e|es)\b|\b(?:maison|residence|clinique|patisserie|epicerie|cave|halles?)\b|\b(?:suis|etais|passe|arrive|reviens|viens)\s+(?:passe\s+)?(?:a la|au|aux|a l'|de la|de l'|du|des)\s+(?!(?:chambre|machine|lave|four|frigo|armoire|plonge|camion|voiture|bureau|vitrine|groupe)\b)[a-z]{3,}/;
// Un nom propre au milieu d'une phrase, hors marques de machines.
const NOM_PROPRE = /[a-zàâçéèêëîïôûùü,]\s+(?!(?:Polarys|Glac[ée]o|Vulcane|Frigonord|Thermaline|Inoxa|Kalda)\b)[A-ZÀÂÇÉÈÊËÎÏÔÛÙÜ][a-zàâçéèêëîïôûùü']{2,}/;

/** Le texte sans les formules de politesse : s'il ne reste rien, ce n'est pas un bon. */
export const estVide = (texte: string) => simple(texte).replace(POLITESSE, "").replace(/[^a-z0-9]/g, "").length < 4;

/** Ce qu'il manque pour écrire le bon, dans l'ordre où on le demande. */
/** Au-delà d'une journée de travail, le technicien explique pourquoi avant que la facture parte. */
export const HEURES_MAX = 8;
const DEPASSEMENT_DIT = /depassement d'horaire/;
const DUREE_EN_HEURES = /(?<!(?:à|vers|dès) )\b(\d{1,3})\s*h(?:eures?)?(?:\s*\d{1,2})?\b(?:\s*sur place)?/gi;

/** Les heures entières annoncées dans le bon (« 24h sur place » → 24), ou 0. Une heure d'arrivée (« à 14h ») ne compte pas. */
export function heuresDites(texte: string): number {
  return Math.max(0, ...[...texte.matchAll(DUREE_EN_HEURES)].map((m) => Number(m[1])));
}
/** Le technicien s'est trompé d'heures : on retire la durée, elle sera redemandée. */
export const sansDuree = (texte: string) => texte.replace(DUREE_EN_HEURES, "").replace(/,\s*([.,]|$)/g, "$1").trim();

export function manques(texte: string, clientConnu: boolean): Champ[] {
  if (estVide(texte)) return clientConnu ? ["travail", "duree", "resultat"] : ["client", "travail", "duree", "resultat"];
  const t = simple(texte);
  const liste: Champ[] = [];
  if (!clientConnu && !CLIENT.test(t) && !NOM_PROPRE.test(texte)) liste.push("client");
  if (!TRAVAIL.test(t)) liste.push("travail");
  if (ABSENT.test(t)) return liste; // personne sur place : ni durée ni résultat à demander
  if (!DUREE.test(t)) liste.push("duree");
  else if (heuresDites(texte) > HEURES_MAX && !DEPASSEMENT_DIT.test(t)) liste.push("depassement");
  if (!RESULTAT.test(t.replace(EN_PANNE, ""))) liste.push("resultat");
  return liste;
}

export const QUESTIONS: Record<Champ, { texte: string; relance: string; choix: string[] }> = {
  client: { texte: "Vous étiez chez quel client ?", relance: "Je n'ai pas compris le client. Dites juste son nom, par exemple « Le Comptoir du Coin Gare 48 ».", choix: [] },
  travail: { texte: "Qu'avez-vous fait, et sur quelle machine ?", relance: "Je n'ai pas compris le travail. Par exemple : « J'ai changé la pompe du lave-vaisselle ».", choix: ["Le client était absent"] },
  duree: { texte: "Combien de temps êtes-vous resté sur place ?", relance: "Je n'ai pas compris le temps. Par exemple : « 1 h 20 » ou « 45 minutes ».", choix: ["30 minutes", "1 heure", "1 h 30", "2 heures"] },
  depassement: { texte: "C'est plus qu'une journée de travail. Pourquoi ce dépassement d'horaire ?", relance: "Dites-moi la raison en quelques mots. Par exemple : « Panne complexe ».", choix: ["Panne complexe", "Attente sur place", "Plusieurs techniciens", "Je me suis trompé d'heures"] },
  resultat: { texte: "Et maintenant, ça marche ?", relance: "Dites-moi si la machine est réparée, ou ce qu'il manque.", choix: ["Oui, c'est réparé", "Il manque une pièce", "Non, toujours en panne", "Il faut un devis"] },
};

/** Transforme une réponse courte en phrase du récit. Rend null si elle ne répond pas à la question. */
export function phraseReponse(champ: Champ, reponse: string): string | null {
  const r = reponse.trim().replace(/[.\s]+$/, "");
  const t = simple(r);
  if (champ === "resultat") {
    if (/^(?:oui|ouais|yes|ok|c'est bon)\b/.test(t) && !/\b(?:pas|plus)\b/.test(t)) return "C'est réparé, ça marche.";
    if (/^non$/.test(t)) return "Toujours en panne.";
    if (/manqu\w* une piece/.test(t)) return "Il manque une pièce, à commander.";
    // « ça marche pas » : on l'écrit noir sur blanc, pour qu'il ne soit jamais lu comme « ça marche ».
    if (new RegExp(EN_PANNE.source).test(t) || /marche toujours pas/.test(t)) return `${r}, toujours en panne.`;
    return RESULTAT.test(t) ? `${r}.` : null;
  }
  if (champ === "duree") {
    if (/^\d{1,3}$/.test(t)) return Number(t) > 0 ? `${t} minutes sur place.` : null;
    return DUREE.test(t) ? `${r} sur place.` : null;
  }
  if (estVide(r)) return null;
  if (champ === "depassement") return `Dépassement d'horaire : ${r.charAt(0).toLowerCase()}${r.slice(1)}.`;
  if (champ === "client") return /^(?:chez|au|a l|je (?:suis|sors|etais))\b/.test(t) ? `${r}.` : `Chez ${r}.`;
  return TRAVAIL.test(t) ? `${r}.` : null;
}

/** Le bon complet : ce qui a été dit, dans l'ordre. Un simple « bonjour » n'y entre pas. */
export const recit = (morceaux: string[]) =>
  morceaux.map((m) => m.trim()).filter((m) => !estVide(m) || /réparé|panne/.test(m)).map((m) => (/[.!?]$/.test(m) ? m : `${m}.`)).join(" ");
