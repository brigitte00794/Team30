import assert from "node:assert/strict";
import { test } from "node:test";
import { lirePreuve, nomMachine } from "./preuves.ts";

const p = (cle: string, valeur: string) => lirePreuve({ source: "Stocks", cle, valeur });

test("aucune donnée technique ne s'affiche", () => {
  assert.equal(p("retour_a_planifier", '{"agence": "Vénissieux"}'), null);
  assert.equal(p("POMPE-INO-100", "camion=0, Gennevilliers=0, Vénissieux=0, seuil=0"), null);
  assert.equal(p("POMPE-INO-100", "camion=0, Gennevilliers=5, Vénissieux=0, seuil=6"), "Stocks · POMPE-INO-100 : 0 dans le camion, 5 à Gennevilliers, 0 à Vénissieux");
});

test("la marque n'est pas répétée", () => {
  assert.equal(nomMachine("Lave-vaisselle à capot Inoxa — cuisine", "Inoxa"), "Lave-vaisselle à capot Inoxa — cuisine");
  assert.equal(nomMachine("Lave-vaisselle", "Inoxa"), "Lave-vaisselle Inoxa");
});
