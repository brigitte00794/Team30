// Tests des formats d'affichage (le front formate, il ne calcule rien). Lancer : npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import {
  dateLongue,
  duree,
  formaterChiffre,
  jourCourt,
  libelleStatutVisite,
  libelleTypeVisite,
  LIBELLE_ISSUE,
  montant,
  trierDecisions,
} from "./format.ts";

// Intl met des espaces insécables (fines ou non) : on les ramène à des espaces simples pour comparer.
const espaces = (s: string) => s.replace(/[\u00a0\u202f]/g, " ");

test("montants en centimes affichés en euros à la française", () => {
  assert.equal(espaces(montant(19800)), "198,00 €");
  assert.equal(espaces(montant(123456)), "1 234,56 €");
  assert.equal(espaces(montant(0)), "0,00 €");
});

test("durées lisibles par un technicien", () => {
  assert.equal(duree(80), "1 h 20");
  assert.equal(duree(60), "1 h");
  assert.equal(duree(125), "2 h 05");
  assert.equal(duree(45), "45 min");
});

test("dates en français, sans décalage de fuseau", () => {
  assert.equal(jourCourt("2026-12-01"), "Mar. 1 déc.");
  assert.equal(jourCourt("2026-12-05"), "Sam. 5 déc.");
  assert.equal(dateLongue("2026-12-01"), "1er décembre 2026");
  assert.equal(dateLongue("2026-11-16"), "16 novembre 2026");
});

test("chaque issue a un libellé français", () => {
  assert.deepEqual(LIBELLE_ISSUE, { valide: "Fait", a_valider: "À valider", bloque: "Bloqué" });
});

test("valeurs inconnues : jamais de code brut à l'écran", () => {
  assert.equal(libelleTypeVisite("revisite"), "Retour avec la pièce");
  assert.equal(libelleTypeVisite("valeur_inconnue"), "Intervention");
  assert.equal(libelleStatutVisite("en_attente_piece"), "Pièce attendue");
  assert.equal(libelleStatutVisite("valeur_inconnue"), null);
});

test("décisions rangées dans l'ordre métier, les types inconnus à la fin", () => {
  const types = trierDecisions([
    { type: "message_client" },
    { type: "garantie" },
    { type: "inconnu" as never },
    { type: "facture" },
    { type: "piece_retour" },
  ]).map((d) => d.type);
  assert.deepEqual(types, ["facture", "garantie", "piece_retour", "message_client", "inconnu"]);
});

test("gros chiffres de la direction", () => {
  assert.equal(espaces(formaterChiffre({ unite: "cents", environ: true }, 50_000_000)), "≈ 500 k€");
  assert.equal(espaces(formaterChiffre({ unite: "cents" }, 19800)), "198,00 €");
  assert.equal(espaces(formaterChiffre({ unite: "pourcent" }, 23)), "23 %");
  assert.equal(espaces(formaterChiffre({ unite: "nombre" }, 1854)), "1 854");
  assert.equal(formaterChiffre({ unite: "nombre" }, null), "—");
});

test("un compteur qui monte garde l'unité de sa valeur finale", () => {
  assert.equal(espaces(formaterChiffre({ unite: "cents", environ: true }, 500_000, 50_000_000)), "≈ 5 k€");
  assert.equal(espaces(formaterChiffre({ unite: "cents" }, 0, 2_700_000)), "0 k€");
  assert.equal(espaces(formaterChiffre({ unite: "cents" }, 1_234_567)), "12 k€");
});
