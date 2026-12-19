import { CLAUSES } from "./presentation.ts";

// Traduction de l'interface pour le jury. L'application est écrite en français ; ce fichier ne sert que
// si on choisit « EN ». Les mots du technicien ne passent jamais par ici (voir components/langue.tsx).

const MOTS: Record<string, string> = {
  // Accueil
  "Le technicien dit ce qu'il a fait. Dicte prépare la facture, la garantie et la suite.": "The technician says what was done. Dicte prepares the invoice, the warranty claim and the next steps.",
  Technicien: "Technician", Bureau: "Back office", Direction: "Management",
  "Dicter un bon depuis son téléphone": "Dictate a job report from a phone",
  "Valider les cas douteux en un clic": "Approve unclear cases in one click",
  "Voir l'argent perdu et ce qu'on récupère": "See the money lost and what can be recovered",
  "Brévane Froid & Cuisine est une entreprise fictive. Projet réalisé au hackathon Kaoly, le 19 décembre 2026.": "Brévane Froid & Cuisine is a fictional company. Built at the Kaoly hackathon on 19 December 2026.",
  "Données d'exemple": "Sample data", "Données d'exemple.": "Sample data.",
  "Confidentialité et mentions légales": "Privacy and legal notice", Confidentialité: "Privacy", "Démo publique : pas de vraies données personnelles.": "Public demo: no real personal data.",
  "Cette page n'existe pas.": "This page does not exist.", "Retour à l'accueil": "Back to home",
  // Preuve
  Preuve: "Proof", "La preuve": "The proof",
  "50 vraies fiches de Lyon, comparées aux vraies factures": "50 real Lyon paper slips, compared with the real invoices",
  "50 vraies fiches papier de Lyon, tirées au hasard. Dicte lit chaque fiche et chiffre l'intervention. On compare avec la facture que Brévane a vraiment émise.": "50 real Lyon paper slips, drawn at random. Dicte reads each slip and prices the job. We compare it with the invoice Brévane actually issued.",
  "Le client, la machine et le type de visite sont connus, comme sur le téléphone du technicien. Tout est recalculé en direct par le serveur.": "The customer, the machine and the type of visit are known, as on the technician's phone. Everything is recomputed live by the server.",
  "Le serveur rejoue les 50 bons…": "The server is replaying the 50 slips…",
  "au même montant que la vraie facture, à 1 € près": "same amount as the real invoice, within €1",
  "d'écart médian avec la vraie facture": "median gap with the real invoice",
  "pièces identifiées comme sur le bon": "parts identified as on the slip",
  "Parfois, l'écart vient de la facture.": "Sometimes the gap comes from the invoice.",
  "Facturé par Brévane :": "Invoiced by Brévane:", ". Calcul de Dicte, avec la pièce :": ". Dicte's amount, with the part:",
  "Les écarts, sans rien cacher": "The gaps, nothing hidden",
  "écarts envoyés au bureau avant toute facture. Les autres sont la prochaine chose à corriger.": "gaps sent to the back office before any invoice. The others are the next thing to fix.",
  "Au même montant": "Same amount", "Même montant": "Same amount",
  "Écart, passé seul": "Gap, passed on its own", "Écart, envoyé au bureau": "Gap, sent to the back office",
  "Facture réelle (EBP)": "Real invoice (EBP)", "Calcul de Dicte": "Dicte's amount",
  "Grille tarifaire 2026": "2026 price list", "Conditions des contrats 2026": "2026 contract terms", "Garanties des fabricants": "Manufacturer warranties", "Obligations fluides 2026": "2026 refrigerant rules",
  // Technicien
  "Qui êtes-vous ?": "Who are you?", "Votre journée s'ouvre ensuite. Le téléphone s'en souviendra.": "Your day opens next. The phone will remember you.",
  "Chargement des techniciens…": "Loading technicians…", "Aucun technicien dans cette agence.": "No technician in this branch.",
  Réessayer: "Try again", Changer: "Switch", "Ma journée": "My day", "Autre intervention": "Another job",
  "Votre journée arrive…": "Loading your day…", "Aucune visite prévue aujourd'hui.": "No visit planned today.",
  Dépannage: "Repair", "Visite préventive": "Preventive visit", "Retour avec la pièce": "Return visit with the part", Intervention: "Job",
  "En cours": "In progress", "Pièce attendue": "Waiting for part", Urgent: "Urgent",
  "Racontez votre intervention.": "Tell us about the job.",
  "Le client, la machine, ce que vous avez changé et le temps passé. Dicte prépare le reste.": "The customer, the machine, what you replaced and the time spent. Dicte does the rest.",
  "Dites le nom du client : Dicte le retrouve.": "Say the customer's name: Dicte finds it.",
  "Pas de micro ? Touchez un exemple :": "No microphone? Tap an example:", Écrit: "Typed", "Dicte lit votre bon…": "Dicte is reading your report…",
  "a décidé :": "decided:", "demande :": "asks:", "Nouveau bon": "New report", Écrire: "Type", Exemples: "Examples",
  "Je vous écoute… touchez pour finir": "Listening… tap to finish", "Touchez le micro et parlez": "Tap the microphone and speak",
  "Pas de dictée sur ce navigateur : écrivez votre bon": "No dictation in this browser: type your report",
  "Je vous écoute…": "Listening…", "Écrivez votre bon": "Type your report", "Envoyer le bon": "Send the report",
  "Dicter mon bon": "Dictate my report", "Arrêter la dictée": "Stop dictation", "Votre réponse": "Your answer", Répondre: "Answer",
  "Client à préciser": "Customer to confirm", "client à préciser": "customer to confirm", "Machine à préciser": "Machine to confirm", "Hors contrat": "No contract",
  "Voici ce que j'ai compris": "Here is what I understood", Écouter: "Listen", Arrêter: "Stop", Oui: "Yes", Corriger: "Correct", "Votre récit": "Your report", "Parler": "Speak", "J'ai fini": "I'm done", "Envoyer": "Send", "Parlez ou écrivez : le résultat est le même.": "Speak or type: the result is the same.", "Je vous écoute. Touchez « J'ai fini » à la fin.": "Listening. Tap “I'm done” at the end.", "Pas de dictée sur ce navigateur : écrivez votre bon.": "No dictation in this browser: type your report.", "Pour essayer, touchez un exemple :": "To try it, tap an example:",
  "Revoir le guide": "See the guide again", "Parlez": "Speak", "Touchez ce bouton et racontez : le client, la machine, ce que vous avez fait. Touchez « J'ai fini » à la fin.": "Tap this button and tell us: the customer, the machine, what you did. Tap “I'm done” at the end.", "Ou écrivez": "Or type", "Trop de bruit, ou pas envie de parler ? Écrivez la même chose ici.": "Too noisy, or you would rather not speak? Type the same thing here.", "Pour essayer": "To try it", "Touchez un exemple : Dicte le traite comme un vrai bon.": "Tap an example: Dicte handles it like a real job.", "Vérifiez, c'est tout": "Check it, that's all", "Dicte montre ce qu'il a compris. Touchez « Oui » ou « Corriger ». La facture et la suite partent au bureau.": "Dicte shows what it understood. Tap “Yes” or “Correct”. The invoice and the next steps go to the back office.", "Écouter cette étape": "Listen to this step", "Passer": "Skip", "Suivant": "Next", "C'est parti": "Let's go", "Voir un vrai cas": "See a real case", "à récupérer chez le fabricant": "to recover from the manufacturer", "Vous n'en avez pas parlé. Dicte l'a trouvé.": "You never mentioned it. Dicte found it.", "Il manque une photo de la plaque.": "A photo of the nameplate is missing.", "La garantie que tout le monde a oubliée": "The warranty everyone forgot", "Bon du 8 octobre, rejoué. La vraie date limite est le 7 décembre.": "Job from 8 October, replayed. The real deadline is 7 December.", "Procédure de dépannage": "Repair procedure", "C'est envoyé au bureau": "Sent to the back office", "C'est traité, rien à ajouter": "All done, nothing to add", "Voir au bureau": "See in the back office", "Une réparation à facturer": "A repair to invoice", "Un client sous contrat Premium": "A customer with a Premium contract", "Une pièce qui manque": "A missing part", "Le service démarre. Réessayez dans quelques secondes.": "The service is starting. Try again in a few seconds.", "C'est réparé, ça marche.": "It is fixed, it works.",
  "C'est réparé.": "It is fixed.", "Il faut commander une pièce.": "A part must be ordered.", "Ce n'est pas encore réparé.": "It is not fixed yet.", "Il faut faire un devis.": "A quote is needed.",
  "Je n'ai pas bien compris le client.": "I did not catch the customer.", "Je n'ai pas compris le temps passé.": "I did not catch the time spent.", "Je n'ai pas compris si c'est réparé.": "I did not catch whether it is fixed.",
  "C'est quel client ?": "Which customer is it?", "C'est quelle machine ?": "Which machine is it?", Autre: "Other",
  "Pouvez-vous lire la charge et le fluide sur la plaque ?": "Can you read me the refrigerant and charge on the plate?", "Plaque illisible": "Plate not readable",
  "Quelle est la charge de gaz sur la plaque, en kg ?": "What is the refrigerant charge on the plate, in kg?",
  "Sans le client, je ne décide rien. Touchez « Corriger » et ajoutez son nom, ou le bureau s'en chargera.": "Without the customer, I decide nothing. Tap “Correct” and add the name, or the office will handle it.",
  "Bonjour ! Racontez-moi votre intervention.": "Hello! Tell me about the job.", "Merci. Il me manque une information.": "Thank you. I need one more detail.",
  "Vous étiez chez quel client ?": "Which customer were you at?", "Qu'avez-vous fait, et sur quelle machine ?": "What did you do, and on which machine?",
  "C'est plus qu'une journée de travail. Pourquoi ce dépassement d'horaire ?": "That is more than a working day. Why so many hours?", "Dites-moi la raison en quelques mots. Par exemple : « Panne complexe ».": "Give me the reason in a few words. For example: “Panne complexe” (complex fault).",
  "Panne complexe": "Complex fault", "Attente sur place": "Waiting on site", "Plusieurs techniciens": "Several technicians", "Je me suis trompé d'heures": "I got the hours wrong",
  "Combien de temps êtes-vous resté sur place ?": "How long were you on site?", "Et maintenant, ça marche ?": "Does it work now?",
  "Je n'ai pas compris le client. Dites juste son nom, par exemple « Le Comptoir du Coin Gare 48 ».": "I did not catch the customer. Just say the name, for example “Le Comptoir du Coin Gare 48”.",
  "Je n'ai pas compris le travail. Par exemple : « J'ai changé la pompe du lave-vaisselle ».": "I did not catch the work done. For example: “I replaced the dishwasher pump”.",
  "Je n'ai pas compris le temps. Par exemple : « 1 h 20 » ou « 45 minutes ».": "I did not catch the time. For example: “1 h 20” or “45 minutes”.",
  "Dites-moi si la machine est réparée, ou ce qu'il manque.": "Tell me whether the machine is fixed, or what is missing.",
  "Le client était absent": "The customer was not there", "1 heure": "1 hour", "2 heures": "2 hours", "Oui, c'est réparé": "Yes, it is fixed", "Il manque une pièce": "A part is missing", "Non, toujours en panne": "No, still broken", "Il faut un devis": "A quote is needed",
  // Décisions
  Fait: "Done", "À valider": "To approve", Bloqué: "Blocked", "Pourquoi ?": "Why?", Offert: "Free", HT: "excl. VAT", Brouillon: "Draft", "· non envoyé": "· not sent",
  Copier: "Copy", Copié: "Copied", "Copie impossible": "Cannot copy", "Ouvrir dans WhatsApp": "Open in WhatsApp", Facture: "Invoice", "Contrôle de fuite": "Leak check", "Contrôle d'étanchéité à proposer": "Leak check to offer", "Message au client": "Message to the customer",
  Déplacement: "Travel", "Main-d'œuvre": "Labour",
  // Bureau
  Tout: "All", Factures: "Invoices", Garanties: "Warranties", Pièces: "Parts", Fluides: "Refrigerants", Contrats: "Contracts", Devis: "Quotes", Messages: "Messages",
  "Toutes les agences": "All branches", "Agence": "Branch", "Export indisponible avec les données d'exemple": "Export not available with sample data", "Exporter les factures (CSV)": "Export invoices (CSV)",
  "Chargement de la file…": "Loading the queue…", "Rien à valider.": "Nothing to approve.", "Toutes les décisions de cette vue sont traitées.": "Every decision in this view has been handled.",
  "Ce que le technicien a dit": "What the technician said", Client: "Customer", Machine: "Machine", "Non retrouvé": "Not found", "Non retrouvée": "Not found", Aucune: "None",
  "Pourquoi en attente": "Why it is waiting", "Traité seul": "Handled automatically", Approuver: "Approve", Refuser: "Reject", "J / K : décision suivante / précédente": "J / K: next / previous decision",
  "Impossible d'approuver tant que la cause du blocage reste vraie : corrigez le bon ou refusez.": "Cannot be approved while the blocking reason stands: correct the report or reject.",
  "Motif du refus": "Reason for rejection", "(obligatoire)": "(required)", "Refuser la décision": "Reject the decision", Annuler: "Cancel",
  "Corriger le bon : Dicte recalcule toutes ses décisions.": "Correct the report: Dicte recalculates every decision.", "Référence du client": "Customer reference",
  "Numéro de la machine (EQ-…)": "Machine number (EQ-…)", Pièce: "Part", "Référence de la pièce": "Part reference", "Temps sur place": "Time on site", "En minutes": "In minutes", "Envoyer la correction": "Send the correction",
  // Direction
  "· Direction · Brévane Froid & Cuisine": "· Management · Brévane Froid & Cuisine", Actualiser: "Refresh", "« Je suis sûre qu'on facture tout ce qu'on fait. »": "“I'm sure we bill everything we do.”",
  "La présidente, en entretien le 16 novembre 2026.": "The CEO, interviewed on 16 November 2026.", "Chargement des chiffres…": "Loading figures…",
  "Où on perd de l'argent": "Where we lose money", "Ce qu'on change lundi": "What we change on Monday", "Ce que l'IA absorbe": "What AI takes on",
  "Lot de contrôle": "Control sample", "des cas.": "of cases.", "Voir les écarts": "See the differences", "Pas encore calculé.": "Not calculated yet.", "Pas encore mesuré.": "Not measured yet.",
  "Lignes sources": "Source rows", Fermer: "Close", "Chargement des lignes…": "Loading rows…",
  // Erreurs
  "Le service ne répond pas. Vérifiez votre connexion et réessayez.": "The service is not responding. Check your connection and try again.",
  "Trop de demandes en même temps. Réessayez dans une minute.": "Too many requests. Try again in a minute.",
};

const MOIS: Record<string, string> = { janv: "Jan", "févr": "Feb", mars: "Mar", avr: "Apr", mai: "May", juin: "Jun", juil: "Jul", août: "Aug", sept: "Sep", oct: "Oct", nov: "Nov", "déc": "Dec" };
const JOURS: Record<string, string> = { Lun: "Mon", Mar: "Tue", Mer: "Wed", Jeu: "Thu", Ven: "Fri", Sam: "Sat", Dim: "Sun" };

// Morceaux variables : montants, durées, dates, compteurs.
const MOTIFS: [RegExp, (...m: string[]) => string][] = [
  [/(\d[\d\s\u202f\u00a0]*)(?:,(\d{2}))?[\s\u202f\u00a0](k?)€/g, (_, e, c, k) => `€${e.replace(/[\s\u202f\u00a0]/g, "").replace(/\B(?=(\d{3})+$)/g, ",")}${c ? `.${c}` : ""}${k}`],
  [/\b(Lun|Mar|Mer|Jeu|Ven|Sam|Dim)\. (\d+) (janv|févr|mars|avr|mai|juin|juil|août|sept|oct|nov|déc)\.?/g, (_, j, n, m) => `${JOURS[j]} ${n} ${MOIS[m]}`],
  [/^Bonjour (.+)$/, (_, n) => `Hello ${n}`],
  [/^(\d+) visites? prévues? aujourd'hui\.$/, (_, n) => `${n} visit${n === "1" ? "" : "s"} planned today.`],
  [/^Dicté en (\d+) s$/, (_, n) => `Dictated in ${n} s`],
  [/^Client : (.+)\.$/, (_, n) => `Customer: ${n}.`],
  [/^Pièce : (.+)\.$/, (_, n) => `Part: ${n}.`],
  [/^Temps sur place : (.+)\.$/, (_, n) => `Time on site: ${n}.`],
  [/^Quelle pièce pour « (.+) » \?$/, (_, n) => `Which part for “${n}”?`],
  [/^Garantie (\S+) à réclamer$/, (_, n) => `${n} warranty to claim`],
  [/^Garantie (\S+)$/, (_, n) => `${n} warranty`],
  [/^Ce que disent les exports au 1er décembre 2026 :$/, () => "What the exports of 1 December 2026 show:"],
  [/traitées? seules?$/, () => "handled automatically"],
  [/(^|\s)à valider$/, (_, a) => `${a}to approve`],
  [/\bsur place\b/, () => "on site"],
  [/\bconfiance (\d+)\s%/, (_, n) => `confidence ${n}%`],
  [/(\d+) %/g, (_, n) => `${n}%`],
  [/\bhors contrat\b/, () => "no contract"],
  [/\bHors contrat\b/, () => "No contract"],
  [/\b[Cc]ontrat (Essentiel|Confort|Premium)\b/, (_, f) => `${f} contract`],
];

// Phrases entières écrites par le serveur (backend/app/decisions). Une phrase inconnue reste en français.
const nombres = (s: string) => s.replace(MOTIFS[0][0], (...m) => MOTIFS[0][1](...(m as string[]))).replace(/\bHT\b/g, "excl. VAT");
const contrat = (s: string) => (s === "hors contrat" ? "no contract" : s.replace(/^contrat (.+)$/, "$1 contract"));
const MOIS_LONGS: Record<string, string> = { janvier: "January", "février": "February", mars: "March", avril: "April", mai: "May", juin: "June", juillet: "July", "août": "August", septembre: "September", octobre: "October", novembre: "November", "décembre": "December" };
const VISITES: Record<string, string> = { "dépannage": "Repair", retour: "Return visit", "contrôle d'étanchéité": "Leak check", "visite préventive": "Preventive visit" };
const A_CONFIRMER: [string, string][] = [
  ["client à confirmer", "customer to confirm"], ["machine à confirmer", "machine to confirm"], ["contrat à confirmer", "contract to confirm"], ["pièce à confirmer", "part to confirm"],
  ["durée sur site manquante", "time on site missing"], ["photo de la plaque manquante", "photo of the nameplate missing"], ["montant ≥ 1 500,00 € HT à valider", "amount over €1,500 excl. VAT to approve"],
];
const liste = (s: string) => A_CONFIRMER.reduce((t, [fr, en]) => t.replace(fr, en), s);
const etat = (s: string) => s.replace("à commander", "to order").replace("dans votre camion", "in your van").replace("au magasin", "in the warehouse");
const evite = (s?: string) => (s ? nombres(s).replace(/ Litige évité : (.+) couverts par le contrat (\w+)\./, " Dispute avoided: $1 covered by the $2 contract.") : "");
const PHRASES: [RegExp, (...m: string[]) => string][] = [
  [/^« (.+) » approuvée\.$/, (_, t) => `“${enAnglais(t)}” approved.`],
  [/^« (.+) » refusée\.$/, (_, t) => `“${enAnglais(t)}” rejected.`],
  [/^« (.+) » corrigée et recalculée, montant inchangé\.$/, (_, t) => `“${enAnglais(t)}” corrected and recalculated, same amount.`],
  [/^« (.+) » corrigée et recalculée : (.+) → (.+)\.$/, (_, t, a, b) => `“${enAnglais(t)}” corrected and recalculated: ${nombres(a)} → ${nombres(b)}.`],
  [/^à récupérer chez (\S+)$/, (_, f) => `to recover from ${f}`],
  [/^(\d+) garanties oubliées$/, (_, n) => `${n} forgotten warranties`],
  [/^(.+ €) encore récupérables$/, (_, m) => `${nombres(m)} still recoverable`],
  [/^(.+) : (.+ €) à réclamer avant le (\d+)(?:er)? (\S+) (\d{4})\.$/, (_, c, m, j, mois, a) => `${c}: ${nombres(m)} to claim before ${j} ${MOIS_LONGS[mois] ?? mois} ${a}.`],
  [/^Rien à facturer : (.+)$/, (_, c) => `Nothing to invoice: ${contrat(c)}`],
  [/^Intervention \((.+?)\) à (\S+) \((.+?)\) estimée à (.+? HT) — à valider \((.+)\)\.( Litige .+)?$/, (_, t, a, c, m, l, e) => `${VISITES[t] ?? "Job"} in ${a} (${contrat(c)}), estimated at ${nombres(m)}. To approve: ${liste(l)}.${evite(e)}`],
  [/^Intervention \((.+?)\) à (\S+) \((.+?)\) : (.+? HT)\.( Litige .+)?$/, (_, t, a, c, m, e) => `${VISITES[t] ?? "Job"} in ${a} (${contrat(c)}): ${nombres(m)}.${evite(e)}`],
  [/^Garantie (\S+) réclamable \((.+? HT), limite (\S+)\) — à compléter : (.+)\.$/, (_, f, m, d, l) => `${f} warranty can be claimed (${nombres(m)}, deadline ${d}). To complete: ${liste(l)}.`],
  [/^Pièce (\S+) sous garantie (\S+) \((\d+) mois\) : réclamer (.+? HT) avant le (\S+)\.$/, (_, p, f, n, m, d) => `Part ${p} under ${f} warranty (${n} months): claim ${nombres(m)} before ${d}.`],
  [/^Équipement à (\S+) t éq\. CO₂ \((\S+) kg (\S+), seuil (\d+) mois, (.+)\) : contrôle obligatoire (.+)\.$/, (_, t, k, g, n, i, s) =>
    `${t.replace(",", ".")} t CO₂ eq. (${k} kg ${g}, every ${n} months, ${i === "aucun contrôle enregistré" ? "no check on record" : i.replace("dernier contrôle", "last check")}): mandatory leak check due, ${s.includes("hors contrat") ? `to offer at ${nombres(s.replace(/^.* à (?=\d)/, ""))}` : "included in the contract"}.`],
  [/^Pièce (.+?) : (à commander|dans votre camion|au magasin.*)$/, (_, p, s) => `Part ${p}: ${etat(s)}`],
  [/^Pièce (.+?) \((\S+)\) : (.+?)\.( Retour à planifier \(déplacement non refacturé\)\.)?( Suggestion .+)?$/, (_, p, ref, s, x) => `Part ${p} (${ref}): ${etat(s)}.${x ? " Return visit to plan (travel not billed again)." : ""}`],
  [/^Brouillon de message pour (.+) \(.+\) — non envoyé\.$/, (_, n) => `Draft message for ${n}, not sent.`],
  [/^(.+) est hors contrat avec (\d+) dépannages sur 12 mois \((.+) facturés\) : proposer Confort \((.+)\/an\) ou Essentiel \((.+)\/an\)\.$/, (_, n, k, p, c, e) => `${n} has no contract and had ${k} repairs in 12 months (${nombres(p)} invoiced): offer Confort (${nombres(c)}/year) or Essentiel (${nombres(e)}/year).`],
  [/^Proposer contrat Confort \(.+$/, () => "Offer a Confort contract"],
  [/^Déplacement forfaitaire \((.+)\)$/, (_, a) => `Travel, flat fee (${a})`],
  [/^Déplacement retour \((.+)\)(.*)$/, (_, a, x) => `Return travel (${a})${x ? ", not billed again" : ""}`],
  [/^Main-d'œuvre( retour)? \((\d+)(?:,(\d+))? h\)$/, (_, x, h, d) => `Labour${x ? ", return visit" : ""} (${h}${d ? `.${d}` : ""} h)`],
  [/^Contrôle réglementaire d'étanchéité \((.+)\)$/, (_, a) => `Regulatory leak check (${a.replace(/, périodicité (\d+) mois/, ", every $1 months")})`],
  [/^Prix d'achat pièce (.+)$/, (_, p) => `Part purchase price: ${p}`],
  [/^(.+?) · (\S+) : (\d+) dans le camion, (\d+) à Gennevilliers, (\d+) à Vénissieux$/, (_, _s, p, c, g, v) => `Stock · ${p}: ${c} in the van, ${g} in Gennevilliers, ${v} in Vénissieux`],
  [/^(.+?) · Litige évité : (.+)$/, (_, _s, m) => `Dispute avoided: ${nombres(m)}`],
  [/^Forfait main-d'œuvre garantie constructeur$/, () => "Manufacturer flat labour allowance"],
];

const cle = (s: string) => s.replace(/’/g, "'").replace(/[\s\u202f\u00a0]+/g, " ").trim();
const clauseAnglaise = (en: string) => (en.startsWith("|") ? en.split("|").map((c) => c.trim()).filter(Boolean).join(" · ") : en.replace(/ \(`[^`]*`\)/, ""));
const INDEX = new Map([
  ...Object.entries(MOTS).map(([fr, en]) => [cle(fr), en] as const),
  ...CLAUSES.map(([en, fr]) => [cle(fr), clauseAnglaise(en)] as const),
]);

/** Le texte anglais, ou le texte reçu si on n'a pas de traduction sûre. */
export function enAnglais(texte: string): string {
  const coeur = texte.trim();
  if (!coeur) return texte;
  let exact = INDEX.get(cle(coeur));
  if (!exact) {
    const normal = coeur.replace(/[\u202f\u00a0]/g, " ");
    const phrase = PHRASES.find(([motif]) => motif.test(normal));
    if (phrase) exact = normal.replace(phrase[0], (...m) => phrase[1](...(m as string[])));
  }
  let en = exact ?? coeur;
  // Une phrase entière écrite par le serveur reste en français : mieux que moitié-moitié.
  if (!exact && coeur.length <= 90) for (const [motif, par] of MOTIFS) en = en.replace(motif, (...m) => par(...(m as string[])));
  return en === coeur ? texte : texte.replace(coeur, () => en);
}
