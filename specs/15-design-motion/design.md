# Design — 15 Design et animations

## Direction
Éditorial et artisanal, proche de l'identité Kaoly (fond crème, encre noire, rouge d'accent, titres à empattements),
appliqué avec retenue : un écran = une idée, un gros chiffre. Références par écran : Linear (boîte de réception, raccourcis),
Ramp (validation de dépenses), WhatsApp (conversation, vocal), Stripe (gros chiffres et tableaux de bord sobres).

## Jetons (`frontend/src/styles/theme.css`)
```css
@import "tailwindcss";
@theme {
  --color-papier: #F7F5F0;   --color-carte: #FFFFFF;   --color-encre: #141414;   --color-gris: #6B6B6B;
  --color-trait: #E6E2D9;    --color-accent: #C8102E;  /* marque et micro en écoute */
  --color-fait: #1F7A4D;     --color-attente: #B26B00; --color-bloque: #9F1D1D;
  --font-titre: "Instrument Serif", Georgia, serif;
  --font-texte: "Inter Variable", system-ui, sans-serif;
  --radius-carte: 14px;      --shadow-carte: 0 1px 2px rgb(20 20 20 / .06), 0 6px 20px rgb(20 20 20 / .06);
}
```
Paquets : `@fontsource/instrument-serif`, `@fontsource-variable/inter`, `motion`, `lucide-react`.
Icônes des issues : `CheckCircle2` (Fait), `Clock3` (À valider), `OctagonX` (Bloqué).
Icônes des décisions : `Receipt` facture, `ShieldCheck` garantie, `Package` pièce, `Wind` fluides, `FileSignature` contrat,
`FileText` devis, `MessageSquare` message.

## Animations (bibliothèque `motion`)
```tsx
<motion.ul initial="cache" animate="visible" variants={{ visible: { transition: { staggerChildren: 0.12 } } }}>
  {decisions.map(d => (
    <motion.li key={d.id} variants={{ cache: { opacity: 0, y: 16, scale: .98 },
      visible: { opacity: 1, y: 0, scale: 1, transition: { type: "spring", stiffness: 420, damping: 32 } } }}>
      <CarteDecision d={d} />
    </motion.li>))}
</motion.ul>
```
- Compteurs : `animate(0, valeur, { duration: .9, ease: "easeOut", onUpdate })` puis `Intl.NumberFormat("fr-FR")`.
- Micro : anneau `--color-accent` en pulsation CSS (`@keyframes`, 1,2 s) pendant l'écoute.
- Citations : `<mark>` dont le fond passe de transparent à `#F2E7C9` en 300 ms.
- `useReducedMotion()` → variantes de simple fondu.

Inspirations de mouvement (anime.js, Lottie, Motion Canvas, Remotion, Konva) : on retient l'idée de cascade et de
compteur ; on n'ajoute pas leurs dépendances aujourd'hui.
