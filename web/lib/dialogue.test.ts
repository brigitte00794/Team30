import assert from "node:assert/strict";
import { test } from "node:test";
import { estVide, heuresDites, sansDuree, manques, phraseReponse, recit } from "./dialogue.ts";

test("une salutation n'est pas un bon", () => {
  for (const t of ["bonjour", "Bonjour !", "salut ça va", "allo allo", "ok merci", "test", "euh"]) assert.ok(estVide(t), t);
  assert.deepEqual(manques("bonjour", false), ["client", "travail", "duree", "resultat"]);
  assert.deepEqual(manques("bonjour", true), ["travail", "duree", "resultat"]);
});

test("un bon complet part sans question", () => {
  for (const t of [
    "Je sors du Comptoir du Coin Gare 48. La chambre froide Glacéo était en alarme, j'ai changé le régulateur, référence REGUL-GLA-100. C'est reparti, 1h20 sur place.",
    "chez pizza nino jé chanjé le compraisseur, y marche nickel, une heure et demi",
    "Je sors de chez Resto'Campus à Vaulx-en-Velin. J'ai changé la pompe sur la Glacéo, une heure vingt sur place, il me manquait le joint, je repasse jeudi.",
  ]) assert.deepEqual(manques(t, false), [], t);
  assert.deepEqual(manques("le client était absent", true), []);
});

test("une phrase incomplète : seulement ce qui manque", () => {
  assert.deepEqual(manques("j'ai changé la pompe", false), ["client", "duree", "resultat"]);
  assert.deepEqual(manques("le frigo marche plus, chez Pizza Nino", false), ["duree", "resultat"]);
  assert.deepEqual(manques("je suis chez Pausa Café", false), ["travail", "duree", "resultat"]);
  assert.deepEqual(manques("j'ai changé le régulateur Glacéo, 1h, c'est bon", false), ["client"]);
});

test("les réponses courtes deviennent des phrases, le reste est refusé", () => {
  assert.equal(phraseReponse("client", "Pizza Nino"), "Chez Pizza Nino.");
  assert.equal(phraseReponse("client", "bonjour"), null);
  assert.equal(phraseReponse("duree", "45"), "45 minutes sur place.");
  assert.equal(phraseReponse("duree", "je sais plus"), null);
  assert.equal(phraseReponse("resultat", "oui"), "C'est réparé, ça marche.");
  assert.equal(phraseReponse("resultat", "non"), "Toujours en panne.");
  assert.equal(phraseReponse("resultat", "ça marche pas"), "ça marche pas, toujours en panne.");
  assert.equal(phraseReponse("travail", "bonjour"), null);
});

test("le récit garde les mots du technicien, sans le bonjour", () => {
  assert.equal(recit(["bonjour", "Chez Pizza Nino.", "j'ai changé la pompe", "C'est réparé."]), "Chez Pizza Nino. j'ai changé la pompe. C'est réparé.");
});

test("un client dicté sans majuscules n'est pas redemandé", () => {
  const suite = " le lave-vaisselle est en panne il me manquait la pompe je dois repasser 45 minutes sur place";
  for (const debut of ["Je suis à la maison des lilas centre 52", "je suis passé au petit de la mairie sud 43", "je viens du saigon bis 8"]) {
    assert.deepEqual(manques(debut + suite, false), []);
  }
  assert.deepEqual(manques("je suis passé, j'ai réparé le four, ça marche, 1 heure", false), ["client"]);
});

test("24 h sur place : Dicte demande pourquoi, une seule fois", () => {
  const bon = "Je sors du Comptoir du Coin Gare 48. J'ai changé le régulateur. C'est reparti, 24h sur place.";
  assert.deepEqual(manques(bon, false), ["depassement"]);
  assert.deepEqual(manques(`${bon} ${phraseReponse("depassement", "Panne complexe")}`, false), []);
  assert.deepEqual(manques(sansDuree(bon), false), ["duree"]);
  assert.deepEqual(manques(bon.replace("24h", "3h"), false), []);
  assert.deepEqual(manques(bon.replace("24h", "8 h"), false), []);
  assert.equal(heuresDites("Arrivé à 14h, 1 h 20 sur place"), 1);
});
