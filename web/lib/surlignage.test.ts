// Tests du découpage du texte du technicien en segments surlignés (citations).
// Lancer : npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { decouperCitations, type Segment } from "./surlignage.ts";

const BON =
  "Je sors du Comptoir du Coin Gare 48. La chambre froide Glacéo était en alarme, j'ai changé le régulateur, référence REGUL-GLA-100. 1h20 sur place.";

const recoller = (segments: Segment[]) => segments.map((s) => s.texte).join("");
const champs = (segments: Segment[]) => segments.filter((s) => s.champ !== null).map((s) => s.champ);

test("sans citation, un seul segment non surligné", () => {
  assert.deepEqual(decouperCitations("Bonjour", []), [{ texte: "Bonjour", champ: null }]);
});

test("une citation trouvée est isolée, le texte reste identique", () => {
  const segments = decouperCitations(BON, [{ champ: "piece", extrait: "REGUL-GLA-100" }]);
  assert.equal(recoller(segments), BON);
  assert.deepEqual(
    segments.filter((s) => s.champ !== null),
    [{ texte: "REGUL-GLA-100", champ: "piece" }],
  );
});

test("les citations suivent l'ordre du texte, pas l'ordre reçu", () => {
  const segments = decouperCitations(BON, [
    { champ: "duree", extrait: "1h20 sur place" },
    { champ: "client", extrait: "Comptoir du Coin Gare 48" },
  ]);
  assert.deepEqual(champs(segments), ["client", "duree"]);
  assert.equal(recoller(segments), BON);
});

test("insensible à la casse et à l'apostrophe typographique, sans changer le texte affiché", () => {
  const segments = decouperCitations("J’ai changé la pompe", [{ champ: "action", extrait: "j'ai changé" }]);
  assert.deepEqual(segments[0], { texte: "J’ai changé", champ: "action" });
  assert.equal(recoller(segments), "J’ai changé la pompe");
});

test("une citation introuvable ou vide ne casse rien", () => {
  const segments = decouperCitations("La pompe", [
    { champ: "piece", extrait: "compresseur" },
    { champ: "vide", extrait: "   " },
  ]);
  assert.deepEqual(segments, [{ texte: "La pompe", champ: null }]);
});

test("deux citations qui se chevauchent : la première reçue est gardée, aucune lettre en double", () => {
  const segments = decouperCitations("chambre froide Glacéo", [
    { champ: "machine", extrait: "chambre froide" },
    { champ: "marque", extrait: "froide Glacéo" },
  ]);
  assert.equal(recoller(segments), "chambre froide Glacéo");
  assert.deepEqual(champs(segments), ["machine"]);
});

test("le même extrait cité deux fois surligne deux occurrences différentes", () => {
  const segments = decouperCitations("pompe changée, pompe testée", [
    { champ: "piece", extrait: "pompe" },
    { champ: "controle", extrait: "pompe" },
  ]);
  assert.deepEqual(champs(segments), ["piece", "controle"]);
  assert.equal(recoller(segments), "pompe changée, pompe testée");
});
