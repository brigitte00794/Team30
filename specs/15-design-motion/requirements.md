# Exigences — 15 Design et animations

**Pourquoi :** trois écrans pour trois personnes très différentes (technicien au volant, assistante à son bureau,
présidente sous pression) doivent avoir l'air d'un seul produit, sobre et sûr de lui.
**Enjeu :** la clarté (35 points) et l'image que le jury retient : les cartes de décision qui tombent une à une après le vocal.

## Exigence DSN-1 — Jetons
1. **DSN-1.1** LE SYSTÈME DOIT définir couleurs, typographies, rayons, espacements et ombres en variables CSS (Tailwind 4 `@theme`), sans valeur en dur dans les composants.
2. **DSN-1.2** LE SYSTÈME DOIT associer chaque issue à une couleur **et** une icône **et** un libellé (« Fait », « À valider », « Bloqué »), jamais la couleur seule.
3. **DSN-1.3** LE SYSTÈME DOIT embarquer ses polices (paquets `@fontsource`), sans CDN.
4. **DSN-1.4** LE SYSTÈME DOIT afficher les montants en `fr-FR` (`1 234,56 €`) avec chiffres tabulaires.

## Exigence DSN-2 — Animations utiles
1. **DSN-2.1** LE SYSTÈME DOIT animer l'arrivée des cartes de décision en cascade (120 ms entre deux cartes, ressort court).
2. **DSN-2.2** LE SYSTÈME DOIT animer le micro pendant l'écoute (pulsation) et le surlignage des citations (balayage de 300 ms).
3. **DSN-2.3** LE SYSTÈME DOIT faire monter les compteurs de la direction de 0 à leur valeur en 900 ms.
4. **DSN-2.4** LE SYSTÈME DOIT respecter `prefers-reduced-motion` (animations remplacées par un fondu de 100 ms).
5. **DSN-2.5** LE SYSTÈME DOIT utiliser une seule bibliothèque d'animation (Motion) pour garder le paquet léger.
