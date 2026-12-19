import assert from "node:assert/strict";
import { test } from "node:test";
import { presenter, texteClair } from "./presentation.ts";

test("aucun nom de fichier ni tableau brut ne reste", () => {
  assert.equal(texteClair("garanties_fabricants.md"), "Garanties des fabricants");
  assert.equal(texteClair("Voir `stock/catalogue_pieces.csv`."), "Voir Catalogue des pièces.");
  assert.equal(texteClair("| Kalda | 12 months | PDF form by email |"), "Kalda : 12 mois. Formulaire PDF par mail.");
  assert.equal(texteClair("| A | B |"), "A · B");
  assert.equal(texteClair("Facturer 1 555,59 € HT"), "Facture");
  assert.equal(texteClair("Réclamer garantie Glacéo (248,44 € HT)"), "Garantie Glacéo à réclamer");
});

test("les mots du technicien et les réponses à renvoyer ne changent pas", () => {
  const r = presenter({ bon: { technicien: "E1", texte: "voir factures.csv", citations: [{ champ: "x", extrait: "factures.csv" }] }, choix: [{ valeur: "factures.csv", libelle: "Autre" }] });
  assert.equal(r.bon.texte, "voir factures.csv");
  assert.equal(r.bon.citations[0].extrait, "factures.csv");
  assert.equal(r.choix[0].valeur, "factures.csv");
});
