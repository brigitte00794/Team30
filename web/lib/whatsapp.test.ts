import assert from "node:assert/strict";
import { test } from "node:test";
import { lienWhatsapp, numeroValide } from "./whatsapp.ts";

test("le lien contient le message lisible, sans la mention ni numéro", () => {
  const lien = lienWhatsapp("Bonjour, votre Armoire réfrigérée Glacéo est réparé(e) ce 2026-12-01. Bonne journée, l'équipe Brévane.\n[non envoyé (données fictives)]");
  assert.ok(lien.startsWith("https://wa.me/?text="));
  assert.equal(new URL(lien).searchParams.get("text"), "Bonjour, la réparation de votre Armoire réfrigérée Glacéo est terminée. Bonne journée, l'équipe Brévane.");
});

test("un autre message garde son texte", () => {
  const lien = lienWhatsapp("Bonjour, la pièce est commandée & arrive.\n[non envoyé (données fictives)]");
  assert.equal(new URL(lien).searchParams.get("text"), "Bonjour, la pièce est commandée & arrive.");
});

test("un numéro de démo ouvre directement la bonne conversation", () => {
  assert.equal(numeroValide("+33 6 00 00 00 00"), "33600000000");
  assert.equal(numeroValide("0"), "");
  assert.equal(numeroValide("bonjour"), "");
  assert.ok(lienWhatsapp("Bonjour.", "33600000000").startsWith("https://wa.me/33600000000?text="));
});
