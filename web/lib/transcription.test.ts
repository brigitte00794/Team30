import assert from "node:assert/strict";
import { test } from "node:test";
import { transcrire } from "./transcription.ts";

test("les nombres coupés par le micro sont recollés", () => {
  assert.equal(transcrire("je dois repasser 40 cinq minutes sur place"), "je dois repasser 45 minutes sur place");
  assert.equal(transcrire("1 h 20 cinq"), "1 h 25");
  assert.equal(transcrire("gare 50 six heures de travail"), "gare 50 six heures de travail");
  assert.equal(transcrire("Centre 52, 45 minutes"), "Centre 52, 45 minutes");
});

test("une pièce qui manque est reconnue au présent", () => {
  assert.equal(transcrire("il me manque la pompe"), "il me manquait la pompe");
  assert.equal(transcrire("Il manque une pièce, à commander."), "Il manquait une pièce, à commander.");
  assert.equal(transcrire("il ne manque rien"), "il ne manque rien");
});
