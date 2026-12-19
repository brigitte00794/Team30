// Le serveur cite ses sources par nom de fichier et en anglais. Ici on les remplace par des noms que tout le
// monde comprend, avec le texte français d'origine. Rien n'est inventé : mêmes documents, mêmes phrases.

const DOCUMENTS: [RegExp, string][] = [
  [/grille_tarifaire_2026\.md/, "Grille tarifaire 2026"],
  [/conditions_contrats_2026\.md/, "Conditions des contrats 2026"],
  [/garanties_fabricants\.md/, "Garanties des fabricants"],
  [/memo_fluides_frigorigenes_2026\.md/, "Obligations fluides 2026"],
  [/kit_vehicule_2019\.md/, "Kit des véhicules 2019"],
  [/procedure_depannage_2019\.md/, "Procédure de dépannage"],
  [/stock_vehicules\.csv\s*\/\s*stock_magasins\.csv/, "Stocks"],
  [/stock_(?:vehicules|magasins)\.csv/, "Stocks"],
  [/interventions\w*\.csv/, "Historique des interventions"],
  [/pieces_utilisees\.csv/, "Pièces posées"],
  [/factures\w*\.csv/, "Factures"],
  [/devis\.csv/, "Devis"],
  [/clients\w*\.csv/, "Fiche client"],
  [/contrats_maintenance\.csv/, "Registre des contrats"],
  [/parc_equipements\.csv/, "Fiche machine"],
  [/catalogue_pieces\.csv/, "Catalogue des pièces"],
  [/garanties_constructeur\.csv/, "Demandes de garantie"],
  [/planning_techniciens\.csv|salaries\.csv/, "Planning"],
  [/gabarit_message/, "Modèle de message"],
];

// Anglais (data/context-en) → français (data/documents).
export const CLAUSES: [string, string][] = [
  ["| Travel (flat fee) | €79 excl. VAT | €69 excl. VAT |", "Déplacement (forfait) : 79 € HT en Île-de-France, 69 € HT à Lyon."],
  ["Breakdown repair: travel — included", "Dépannage, déplacement : inclus."],
  ["When the technician has to come back (part to be ordered, unresolved fault), the return travel is never billed again.", "Quand le technicien doit revenir (pièce à commander, panne non résolue), le déplacement du retour n'est jamais refacturé."],
  ["Any equipment containing a fluorinated refrigerant whose charge exceeds 5 tonnes CO2 equivalent must undergo a leak inspection at least every 12 months; above 50 t CO2 eq., every 6 months.", "Au-delà de 5 tonnes équivalent CO₂ de fluide, un contrôle d'étanchéité est obligatoire au moins tous les 12 mois ; au-delà de 50 t, tous les 6 mois."],
  ["An out-of-contract customer who is absent at the appointment pays the travel fee. A contract customer pays nothing.", "Un client hors contrat absent au rendez-vous paie le déplacement. Un client sous contrat ne paie rien."],
  ["Accounting cut-off rule: a report that has not been invoiced six weeks after the service call is never invoiced.", "Règle comptable : un rapport non facturé six semaines après l'intervention ne l'est jamais."],
  ["Breakdown repair: travel — included; Breakdown repair: labor — included", "Dépannage, déplacement et main-d'œuvre : inclus."],
  ["The prices above are list prices; sales reps may grant up to a 10% discount.", "Prix publics ; les commerciaux peuvent accorder jusqu'à 10 % de remise."],
  ["Labor billed per half-hour started, one-hour minimum.", "Main-d'œuvre facturée par demi-heure entamée, une heure minimum."],
  ["Breakdown repair: labor — billed", "Dépannage, main-d'œuvre : facturée."],
  ["Breakdown repair: labor — included", "Dépannage, main-d'œuvre : incluse."],
  ["Parts: catalog selling price (`stock/catalogue_pieces.csv`).", "Pièces : prix de vente du catalogue."],
  ["Breakdown repair: parts — billed", "Dépannage, pièces : facturées."],
  ["Breakdown repair: parts — included", "Dépannage, pièces : incluses."],
  ["Parts installed on the return visit are billed according to the plan.", "Les pièces posées au retour sont facturées selon la formule."],
  ["| Regulatory leak inspection (flat fee) | €145 excl. VAT | €135 excl. VAT |", "Contrôle d'étanchéité réglementaire (forfait) : 145 € HT en Île-de-France, 135 € HT à Lyon."],
  ["Regulatory leak inspection — included", "Contrôle d'étanchéité réglementaire : inclus."],
  ["| Pre-quote visit | free of charge | free of charge |", "Visite avant devis : offerte."],
  ["| Glacéo | 24 months | PDF form by email + photo of the nameplate |", "Glacéo : 24 mois. Formulaire PDF par mail et photo de la plaque signalétique."],
  ["| Polarys | 24 months after commissioning | Online portal, 5 minutes per claim |", "Polarys : 24 mois après mise en service. Portail en ligne, 5 minutes par demande."],
  ["| Vulcane | 24 months | PDF form by email + return of the defective part |", "Vulcane : 24 mois. Formulaire PDF par mail et retour de la pièce défectueuse."],
  ["| Frigonord | 12 months | Email to the distributor with serial number |", "Frigonord : 12 mois. Mail au distributeur avec numéro de série."],
  ["| Thermaline | 12 months | Email to the distributor with serial number |", "Thermaline : 12 mois. Mail au distributeur avec numéro de série."],
  ["| Inoxa | 12 months | Distributor portal (credentials with Martine, who left in 2024) |", "Inoxa : 12 mois. Portail distributeur."],
  ["| Kalda | 12 months | PDF form by email |", "Kalda : 12 mois. Formulaire PDF par mail."],
  ["The manufacturer reimburses via credit note the purchase price of the part and a flat labor allowance of €65 excl. VAT.", "Le fabricant rembourse par avoir le prix d'achat de la pièce et un forfait main-d'œuvre de 65 € HT."],
  ["The claim must be submitted within 60 days of replacing the part. After that, automatic rejection.", "La demande doit être faite dans les 60 jours suivant le remplacement de la pièce. Après, refus systématique."],
];
const compact = (t: string) => t.replace(/\s+/g, " ").trim();
const EN_FRANCAIS = new Map(CLAUSES.map(([en, fr]) => [compact(en), fr]));

const CODES: [RegExp, string][] = [
  [/\(depannage\)/g, "(dépannage)"], [/\(revisite\)/g, "(retour)"], [/\(controle_etancheite\)/g, "(contrôle d'étanchéité)"], [/\(preventive\)/g, "(visite préventive)"],
  [/\(resolu\)/g, "(réparé)"], [/\(piece_a_commander\)/g, "(pièce à commander)"], [/\(non_resolu\)/g, "(pas encore réparé)"], [/\(devis_a_faire\)/g, "(devis à faire)"],
  [/^Message client à valider \(non envoyé \(données fictives\)\)$/, "Message au client"],
  [/\s*\(données fictives\)/g, ""],
  [/^Tu peux me dire la charge et le fluide sur la plaque \?$/, "Pouvez-vous lire la charge et le fluide sur la plaque ?"],
  [/\bdans ton camion\b/g, "dans votre camion"],
  // Titres : le montant est déjà affiché à côté.
  [/^Facturer [\d\s\u202f\u00a0]+,\d{2}\s€ HT$/, "Facture"],
  [/^Réclamer garantie (\S+) \([^)]*€ HT\)$/, "Garantie $1 à réclamer"],
  [/^Ne rien facturer \(0,00\s€ HT — (.+)\)$/, "Rien à facturer : $1"],
  [/^Proposer contrôle d'étanchéité \([^)]*€ HT\)$/, "Contrôle d'étanchéité à proposer"],
];

/** Un texte du serveur, sans nom de fichier, chemin ni code interne. */
export function texteClair(brut: string): string {
  const connu = EN_FRANCAIS.get(compact(brut));
  if (connu) return connu;
  let t = brut;
  for (const [motif, nom] of DOCUMENTS) t = t.replace(new RegExp(`\`?(?:[\\w-]+/)*(?:${motif.source})\`?`, "g"), nom);
  for (const [motif, par] of CODES) t = t.replace(motif, par);
  if (/^\|.*\|$/.test(t.trim())) t = t.split("|").map((c) => c.trim()).filter(Boolean).join(" · "); // ligne de tableau
  return t.replace(/`/g, "");
}

/** Nettoie toute une réponse du serveur. Le bon dicté (`texte` d'un bon) n'est jamais modifié : c'est la preuve. */
export function presenter<T>(v: T): T {
  if (typeof v === "string") return texteClair(v) as T;
  if (Array.isArray(v)) return v.map(presenter) as T;
  if (v === null || typeof v !== "object") return v;
  const bon = "technicien" in v;
  return Object.fromEntries(
    Object.entries(v).map(([k, x]) => [k, (bon && k === "texte") || k === "citations" || k === "valeur" && "libelle" in v ? x : presenter(x)]),
  ) as T;
}
