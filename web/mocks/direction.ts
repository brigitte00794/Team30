// Chiffres de la maquette d'écran (dossier « Dicte — maquettes des écrans »), chargés seulement si
// NEXT_PUBLIC_MOCKS=1, en attendant le calcul du serveur (spec 11). null = pas encore calculé.
// 43 visites en attente de pièce : compté dans data/interventions/interventions_planifiees.csv.
import type { DetailsIndicateur, Direction } from "@/lib/types";

export const direction: Direction = {
  date_donnees: "2026-12-01",
  colonnes: [
    {
      titre: "Où on perd de l'argent",
      principal: { indicateur: "fuite", libelle: "non facturé à Lyon", valeur: 50_000_000, unite: "cents", environ: true },
      phrase: "d'interventions jamais facturées à Lyon en 23 mois, soit environ 3 dépannages hors contrat sur 10. À Paris : 4 %.",
      secondaires: [
        { indicateur: "premium_a_tort", libelle: "Dépannages Premium facturés à tort (Lyon)", valeur: 23, unite: "pourcent" },
        { indicateur: "garanties", libelle: "Pièces sous garantie non réclamées (Paris)", valeur: 4_600_000, unite: "cents", environ: true },
      ],
    },
    {
      titre: "Ce qu'on change lundi",
      principal: { indicateur: "a_facturer_lundi", libelle: "encore facturable", valeur: 2_700_000, unite: "cents", environ: true },
      phrase: "encore facturables : 127 dépannages lyonnais de moins de six semaines.",
      secondaires: [
        { indicateur: "attente_piece", libelle: "Visites de la semaine en attente de pièce", valeur: 43, unite: "nombre" },
        { indicateur: "fluides", libelle: "Machines lyonnaises sans charge de fluide", valeur: 1854, unite: "nombre" },
      ],
    },
    {
      titre: "Ce que l'IA absorbe",
      principal: { indicateur: "taux_auto", libelle: "décisions prises seules", valeur: null, unite: "pourcent" },
      phrase: "des décisions prises seules ; les autres attendent un clic, preuve à l'appui.",
      secondaires: [
        { indicateur: "bons", libelle: "Bons dictés aujourd'hui", valeur: null, unite: "nombre" },
        { indicateur: "charges", libelle: "Charges de fluide lues sur le terrain", valeur: null, unite: "nombre" },
      ],
    },
  ],
  lot_controle: { indicateur: "lot_controle", bons: 50, exacts_pct: null, mode: "regles" },
};

/** Les lignes sources ne viennent que du serveur : la maquette donne les colonnes, sans lignes. */
export function details(indicateur: string): DetailsIndicateur {
  const colonnes: DetailsIndicateur["colonnes"] =
    indicateur === "attente_piece"
      ? [
          { cle: "planif_id", libelle: "Visite", type: "texte" },
          { cle: "client", libelle: "Client", type: "texte" },
          { cle: "date", libelle: "Date prévue", type: "date" },
          { cle: "piece", libelle: "Pièce attendue", type: "texte" },
        ]
      : [
          { cle: "reference", libelle: "Bon", type: "texte" },
          { cle: "client", libelle: "Client", type: "texte" },
          { cle: "date", libelle: "Date", type: "date" },
          { cle: "montant", libelle: "Montant HT", type: "cents" },
        ];
  return { titre: "Lignes sources", colonnes, lignes: [] };
}
