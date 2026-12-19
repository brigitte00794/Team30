// Données d'exemple, chargées seulement si NEXT_PUBLIC_MOCKS=1 (jamais sur le site rendu au jury).
// Techniciens, visites, clients, machines, pièces, prix et clauses viennent de data/ ; les décisions
// montrent la forme que le serveur renverra (CONTRAT-API.md), calculée à la main selon les specs 04 à 09.
// Aucune attente simulée : la réponse arrive tout de suite.
import type { Bon, Clause, Decision, Exemple, Question, ReponseBon, Technicien, Visite } from "@/lib/types";

export const techniciens: Technicien[] = [
  { id: "E097", nom: "Laurent Maillard", initiales: "LMA", agence: "Vénissieux" },
  { id: "E104", nom: "Romain Maillard", initiales: "RMA", agence: "Vénissieux" },
  { id: "E101", nom: "Dylan Deschamps", initiales: "DDE", agence: "Vénissieux" },
  { id: "E092", nom: "Lucas Maillard", initiales: "LMA", agence: "Vénissieux" },
  { id: "E059", nom: "Stéphane Paris", initiales: "SPA", agence: "Gennevilliers" },
  { id: "E085", nom: "Mathieu Chevalier", initiales: "MCH", agence: "Gennevilliers" },
];

// Planning réel du 1er décembre 2026 (data/interventions/interventions_planifiees.csv) ;
// machine_libelle vient de data/parc/ (champ proposé au back).
const v = (
  planif_id: string, creneau: string, client_nom: string, client_ref: string, equipement_id: string,
  machine_libelle: string, type: string, priorite: string, statut: string, piece_attendue: string | null,
): Visite => ({ planif_id, creneau, client_nom, client_ref, equipement_id, machine_libelle, type, priorite, statut, piece_attendue });

export const visites: Record<string, Visite[]> = {
  E097: [
    v("PLAN-2026-0012", "13:30-15:30", "Grand Hôtel des Voyageurs Sud 49", "411LY0702", "EQ-254378", "Machine à glaçons Frigonord", "revisite", "P2", "planifiee", "POMPE-FRI-128"),
    v("PLAN-2026-0097", "15:30-17:30", "L'Auberge Sauvage Bis 3", "411LY1886", "EQ-275562", "Machine à glaçons Frigonord", "preventive", "P3", "planifiee", null),
  ],
  E104: [
    v("PLAN-2026-0081", "08:00-10:00", "Bar de la Mairie Bis 63", "411LY0450", "EQ-249616", "Armoire réfrigérée Kalda", "revisite", "P1", "planifiee", "FLUID-UNI-170"),
    v("PLAN-2026-0087", "13:30-15:30", "Maison Fine Bouche Centre 27", "411LY1092", "EQ-261728", "Cellule de refroidissement Inoxa", "revisite", "P1", "planifiee", "COMP-INO-100"),
  ],
  E101: [
    v("PLAN-2026-0104", "08:00-10:00", "Le Petit Le Terminus Sud 91", "411LY1274", "EQ-264891", "Vitrine réfrigérée Polarys", "preventive", "P3", "planifiee", null),
    v("PLAN-2026-0180", "13:30-15:30", "Pizza Nino Nord 19", "411LY2058", "EQ-278764", "Lave-vaisselle à capot Inoxa", "depannage", "P2", "planifiee", null),
  ],
  E059: [
    v("PLAN-2026-0008", "08:00-10:00", "Pizzeria Fratelli Paris-15e", "CLI-10644", "EQ-110282", "Chambre froide positive Kalda", "revisite", "P1", "planifiee", "COMP-KAL-114"),
    v("PLAN-2026-0074", "10:00-12:00", "L'Atelier Gourmand Centre 85", "CLI-20983", "EQ-233022", "Armoire réfrigérée Kalda", "revisite", "P2", "planifiee", "REGUL-KAL-107"),
    v("PLAN-2026-0149", "10:00-12:00", "Le Zinc des Sports Sud 79", "CLI-20170", "EQ-223151", "Vitrine réfrigérée Kalda", "depannage", "P2", "en_cours", null),
  ],
  E085: [
    v("PLAN-2026-0064", "08:00-10:00", "Le Saigon Bis 8", "CLI-15806", "EQ-171743", "Machine à glaçons Polarys", "revisite", "P1", "planifiee", "ELECV-POL-107"),
    v("PLAN-2026-0147", "08:00-10:00", "Snack Burger Station", "CLI-11349", "EQ-120266", "Vitrine réfrigérée Frigonord", "depannage", "P1", "en_cours", null),
    v("PLAN-2026-0155", "10:00-12:00", "Chez Marcel Gare 17", "CLI-14414", "EQ-155894", "Vitrine réfrigérée Polarys", "depannage", "P1", "en_cours", null),
    v("PLAN-2026-0120", "13:30-15:30", "Maison d'Antan Bis 46", "CLI-18316", "EQ-200926", "Saladette / table réfrigérée Polarys", "preventive", "P3", "planifiee", null),
  ],
};

export const TEXTE_RESTO =
  "Je sors de chez Resto'Campus à Vaulx-en-Velin. J'ai changé la pompe sur la Glacéo, une heure vingt sur place, il me manquait le joint, je repasse jeudi.";
export const TEXTE_COMPTOIR =
  "Je sors du Comptoir du Coin Gare 48. La chambre froide Glacéo était en alarme, j'ai changé le régulateur, référence REGUL-GLA-100. C'est reparti, 1h20 sur place.";

export const exemples: Exemple[] = [
  { technicien: "E097", texte: TEXTE_RESTO },
  { technicien: "E109", texte: TEXTE_COMPTOIR },
];

// Clauses citées mot pour mot (data/documents/), sauf les lignes de tableau, remises en phrase.
const grille = (texte: string): Clause => ({ document: "grille_tarifaire_2026.md", texte });
const garanties = (texte: string): Clause => ({ document: "garanties_fabricants.md", texte });
const catalogue = (texte: string): Clause => ({ document: "catalogue des pièces", texte });
const DEPLACEMENT_LYON = grille("Déplacement (forfait) : 69 € HT à Vénissieux.");
const DEMI_HEURE = grille("Main-d'œuvre facturée par demi-heure entamée, une heure minimum.");
const REMBOURSEMENT = garanties("Le fabricant rembourse par avoir le prix d'achat de la pièce et un forfait main-d'œuvre de 65 € HT.");
const SOIXANTE_JOURS = garanties("La demande doit être faite dans les 60 jours suivant le remplacement de la pièce. Après, refus systématique.");
const GLACEO = garanties("Glacéo : 24 mois. Formulaire PDF par mail + photo de la plaque signalétique.");
const RETOUR: Clause = {
  document: "conditions_contrats_2026.md",
  texte: "Quand le technicien doit revenir (pièce à commander, panne non résolue), le déplacement du retour n'est jamais refacturé.",
};

/** Cas de la maquette d'écran : Resto'Campus, hors contrat, 4 machines Glacéo chez le client. */
export function reponseResto(technicien: string, texte = TEXTE_RESTO): ReponseBon {
  const bon: Bon = {
    id: "demo-resto",
    technicien,
    agence: "Vénissieux",
    date: "2026-12-01",
    texte,
    client: { ref: "411LY0152", nom: "Resto'Campus Vaulx-en-Velin", confiance: 0.98 },
    machine: { id: "EQ-294581", libelle: "Machine à glaçons", marque: "Glacéo", confiance: 0.86 },
    pieces: [
      { ref: "POMPE-GLA-107", libelle: "Pompe de vidange Glacéo 107", quantite: 1, confiance: 0.93 },
      { ref: null, libelle: "Joint", quantite: 1, confiance: 0.6 },
    ],
    duree_sur_site_min: 80,
    resultat: "piece_a_commander",
    contrat: { id: null, formule: null },
    citations: [
      { champ: "client", extrait: "Resto'Campus à Vaulx-en-Velin" },
      { champ: "pieces", extrait: "la pompe" },
      { champ: "machine", extrait: "la Glacéo" },
      { champ: "duree_sur_site_min", extrait: "une heure vingt sur place" },
      { champ: "resultat", extrait: "il me manquait le joint" },
    ],
  };
  const commun = { bon_id: bon.id, brouillon: null, clauses: [] as Clause[], lignes: [], preuves: [] };
  const preuveMachine = { source: "parc_equipements.csv", cle: "EQ-294581", valeur: "mise en service le 29/01/2026, garantie jusqu'au 29/01/2028" };
  const decisions: Decision[] = [
    {
      ...commun,
      id: "demo-resto-facture",
      type: "facture",
      issue: "valide",
      statut: "auto",
      titre: "Facture",
      montant_cents: 33248,
      motif: "Client hors contrat : déplacement, main-d'œuvre arrondie à 1 h 30 et pompe au prix catalogue.",
      lignes: [
        { libelle: "Déplacement", quantite: 1, pu_cents: 6900, total_cents: 6900, offert: false, clause: DEPLACEMENT_LYON },
        { libelle: "Main-d'œuvre (1 h 20 sur place)", quantite: 1.5, pu_cents: 8600, total_cents: 12900, offert: false, clause: DEMI_HEURE },
        { libelle: "Pompe de vidange Glacéo 107", quantite: 1, pu_cents: 13448, total_cents: 13448, offert: false, clause: catalogue("POMPE-GLA-107 : prix de vente 134,48 € HT.") },
      ],
      preuves: [{ source: "clients", cle: "411LY0152", valeur: "aucun contrat actif" }],
    },
    {
      ...commun,
      id: "demo-resto-garantie",
      type: "garantie",
      issue: "a_valider",
      statut: "en_attente",
      titre: "Garantie Glacéo à réclamer",
      montant_cents: 12097,
      motif: "Glacéo demande le formulaire avec la photo de la plaque. À envoyer avant le 30 janvier 2027.",
      lignes: [
        { libelle: "Pompe de vidange Glacéo 107 (prix d'achat)", quantite: 1, pu_cents: 5597, total_cents: 5597, offert: false, clause: REMBOURSEMENT },
        { libelle: "Forfait main-d'œuvre du fabricant", quantite: 1, pu_cents: 6500, total_cents: 6500, offert: false, clause: REMBOURSEMENT },
      ],
      clauses: [GLACEO, SOIXANTE_JOURS],
      preuves: [preuveMachine],
      brouillon:
        "Objet : demande de garantie, pompe de vidange POMPE-GLA-107\n\nBonjour,\n\nNous avons remplacé le 1er décembre 2026 la pompe de vidange (réf. POMPE-GLA-107) de la machine à glaçons Glacéo EQ-294581, mise en service le 29 janvier 2026, chez notre client Resto'Campus à Vaulx-en-Velin.\n\nNous vous demandons le remboursement par avoir du prix d'achat de la pièce (55,97 € HT) et du forfait main-d'œuvre (65,00 € HT).\n\nÀ joindre : votre formulaire rempli et la photo de la plaque signalétique.\n\nBrévane Froid & Cuisine, agence de Vénissieux",
    },
    {
      ...commun,
      id: "demo-resto-joint",
      type: "piece_retour",
      issue: "a_valider",
      statut: "en_attente",
      titre: "Joint à commander, retour jeudi",
      montant_cents: null,
      motif: "Aucun joint en stock à Vénissieux ni à Gennevilliers : commande à passer, retour jeudi 3 décembre.",
      clauses: [RETOUR],
      preuves: [{ source: "stock", cle: "JOINT-UNI", valeur: "joints de porte : 0 à Vénissieux" }],
    },
    {
      ...commun,
      id: "demo-resto-message",
      type: "message_client",
      issue: "a_valider",
      statut: "en_attente",
      titre: "Message au client prêt",
      montant_cents: null,
      motif: "Brouillon à relire : c'est une personne du bureau qui l'envoie, jamais Dicte.",
      brouillon:
        "Bonjour, nous sommes intervenus ce matin sur votre machine à glaçons Glacéo : la pompe de vidange a été remplacée. Il manque un joint, que nous commandons ; notre technicien repassera jeudi 3 décembre pour le poser. Bonne journée, l'équipe Brévane de Vénissieux.",
    },
  ];
  const question: Question = {
    id: "demo-resto-machine",
    texte: "Il y a 4 machines Glacéo chez ce client. Sur laquelle avez-vous changé la pompe ?",
    choix: [
      { valeur: "EQ-294581", libelle: "Machine à glaçons" },
      { valeur: "EQ-294586", libelle: "Cellule de refroidissement" },
      { valeur: "EQ-294599", libelle: "Chambre froide négative" },
      { valeur: "EQ-107132", libelle: "Groupe de condensation" },
    ],
  };
  return { bon, questions: [question], decisions };
}

/** Cas vérifié du kit (web/LISEZMOI.md) : Le Comptoir du Coin Gare 48, régulateur Glacéo, charge inconnue. */
export function reponseComptoir(technicien: string, texte = TEXTE_COMPTOIR): ReponseBon {
  const bon: Bon = {
    id: "demo-comptoir",
    technicien,
    agence: "Vénissieux",
    date: "2026-12-01",
    texte,
    client: { ref: "411LY2166", nom: "Le Comptoir du Coin Gare 48", confiance: 0.97 },
    machine: { id: "EQ-291274", libelle: "Chambre froide positive", marque: "Glacéo", confiance: 0.95 },
    pieces: [{ ref: "REGUL-GLA-100", libelle: "Régulateur électronique Glacéo 100", quantite: 1, confiance: 1 }],
    duree_sur_site_min: 80,
    resultat: "resolu",
    contrat: { id: null, formule: null },
    citations: [
      { champ: "client", extrait: "Comptoir du Coin Gare 48" },
      { champ: "machine", extrait: "chambre froide Glacéo" },
      { champ: "pieces", extrait: "REGUL-GLA-100" },
      { champ: "duree_sur_site_min", extrait: "1h20 sur place" },
    ],
  };
  const commun = { bon_id: bon.id, brouillon: null, clauses: [] as Clause[], lignes: [], preuves: [] };
  const decisions: Decision[] = [
    {
      ...commun,
      id: "demo-comptoir-facture",
      type: "facture",
      issue: "valide",
      statut: "auto",
      titre: "Facture",
      montant_cents: 55559,
      motif: "Client hors contrat : déplacement, main-d'œuvre et pièce sont facturés.",
      lignes: [
        { libelle: "Déplacement", quantite: 1, pu_cents: 6900, total_cents: 6900, offert: false, clause: DEPLACEMENT_LYON },
        { libelle: "Main-d'œuvre (1 h 20 sur place)", quantite: 1.5, pu_cents: 8600, total_cents: 12900, offert: false, clause: DEMI_HEURE },
        { libelle: "Régulateur REGUL-GLA-100", quantite: 1, pu_cents: 35759, total_cents: 35759, offert: false, clause: catalogue("REGUL-GLA-100 : prix de vente 357,59 € HT.") },
      ],
    },
    {
      ...commun,
      id: "demo-comptoir-garantie",
      type: "garantie",
      issue: "a_valider",
      statut: "en_attente",
      titre: "Garantie Glacéo à réclamer",
      montant_cents: 24844,
      motif: "Machine mise en service le 5 septembre 2025, garantie 24 mois. Il manque la photo de la plaque.",
      lignes: [
        { libelle: "Régulateur REGUL-GLA-100 (prix d'achat)", quantite: 1, pu_cents: 18344, total_cents: 18344, offert: false, clause: REMBOURSEMENT },
        { libelle: "Forfait main-d'œuvre du fabricant", quantite: 1, pu_cents: 6500, total_cents: 6500, offert: false, clause: REMBOURSEMENT },
      ],
      clauses: [GLACEO, SOIXANTE_JOURS],
    },
    {
      ...commun,
      id: "demo-comptoir-fluides",
      type: "fluides",
      issue: "bloque",
      statut: "en_attente",
      titre: "Contrôle de fuite",
      montant_cents: null,
      motif: "Charge de gaz absente de la base : impossible de dire si un contrôle d'étanchéité est dû.",
      clauses: [{ document: "memo_fluides_frigorigenes_2026.md", texte: "Tonnes éq. CO2 = charge en kg × PRG du fluide ÷ 1 000." }],
    },
  ];
  const question: Question = { id: "demo-comptoir-charge", texte: "Quelle charge de gaz est écrite sur la plaque, en kg ?", choix: [] };
  return { bon, questions: [question], decisions };
}

let derniere: ReponseBon | null = null;

export function envoyerBon(technicien: string, texte: string): ReponseBon {
  // Deux cas préparés ; tout autre texte reçoit le cas de la maquette d'écran.
  derniere = texte.includes("Comptoir") ? reponseComptoir(technicien, texte) : reponseResto(technicien, texte);
  return derniere;
}

/** La maquette ne recalcule rien : elle retire seulement la question répondue. */
export function repondre(questionId: string): ReponseBon {
  const base = derniere ?? reponseResto("E097");
  derniere = { ...base, questions: base.questions.filter((q) => q.id !== questionId) };
  return derniere;
}
