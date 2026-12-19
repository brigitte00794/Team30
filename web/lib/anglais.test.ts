import assert from "node:assert/strict";
import { test } from "node:test";
import { enAnglais } from "./anglais.ts";
import { texteClair } from "./presentation.ts";

const en = (brut: string) => enAnglais(texteClair(brut));

test("les décisions du serveur se lisent en anglais", () => {
  assert.equal(en("Facturer 555,59 € HT"), "Invoice");
  assert.equal(en("Ne rien facturer (0,00 € HT — contrat Premium)"), "Nothing to invoice: Premium contract");
  assert.equal(en("Intervention (depannage) à Vénissieux (hors contrat) : 555,59 € HT."), "Repair in Vénissieux (no contract): €555.59 excl. VAT.");
  assert.equal(en("Intervention (depannage) à Vénissieux (contrat Premium) : 0,00 € HT. Litige évité : 271,94 € HT couverts par le contrat Premium."), "Repair in Vénissieux (Premium contract): €0.00 excl. VAT. Dispute avoided: €271.94 excl. VAT covered by the Premium contract.");
  assert.equal(en("Garantie Glacéo réclamable (248,44 € HT, limite 2027-01-30) — à compléter : photo de la plaque manquante."), "Glacéo warranty can be claimed (€248.44 excl. VAT, deadline 2027-01-30). To complete: photo of the nameplate missing.");
  assert.equal(en("Équipement à 16,8 t éq. CO₂ (12 kg R449A, seuil 12 mois, aucun contrôle enregistré) : contrôle obligatoire dû, à proposer hors contrat à 135,00 € HT."), "16.8 t CO₂ eq. (12 kg R449A, every 12 months, no check on record): mandatory leak check due, to offer at €135.00 excl. VAT.");
  assert.equal(en("Pièce POMPE-INO-100 : à commander"), "Part POMPE-INO-100: to order");
  assert.equal(enAnglais("« Pièce POMPE-INO-100 : à commander » approuvée."), "“Part POMPE-INO-100: to order” approved.");
  assert.equal(en("Main-d'œuvre (1,5 h)"), "Labour (1.5 h)");
});

test("une phrase inconnue reste telle quelle", () => {
  const t = "Une phrase que personne n'a encore traduite, assez longue pour ne pas être coupée au milieu par des bouts d'anglais.";
  assert.equal(enAnglais(t), t);
});
