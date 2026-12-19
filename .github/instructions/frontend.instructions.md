---
applyTo: "frontend/**"
---
# Front-end Dicte

- React 19 + Vite + TypeScript strict + Tailwind 4 + `motion` + `lucide-react` + `@fontsource` (polices embarquées).
- Trois routes : `/tech` (mobile, 360–430 px), `/bureau` (ordinateur ≥ 1280 px), `/direction` ; `/` = accueil à trois portes.
- Le front **affiche** ce que renvoie l'API (`specs/CONTRAT-API.md`) : il ne calcule ni montant, ni issue, ni date.
- Appels en chemin relatif `/api/...` ; en développement, proxy Vite dont la cible vient de `process.env.API_URL`
  (ne jamais écrire `localhost` en dur : le script officiel de soumission le détecte).
- Maquettes : `src/mocks/*.json` aux formes du contrat, utilisées seulement si `import.meta.env.VITE_MOCKS === "1"`.
- Jetons de design dans `src/styles/theme.css` (spec 15) ; aucune couleur en dur dans les composants.
- Une issue s'affiche toujours avec couleur + icône + libellé : « Fait », « À valider », « Bloqué ».
- Montants : `new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" }).format(cents / 100)`.
- Tout texte venant des données ou du technicien est rendu comme texte (pas de `dangerouslySetInnerHTML`).
- Interface 100 % en français, mots simples ; cibles tactiles ≥ 48 px ; `prefers-reduced-motion` respecté.
