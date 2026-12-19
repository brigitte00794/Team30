import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { AccueilGaranties } from "@/components/accueil-garanties";

// Passez "pret" à true quand l'écran existe.
const PORTES = [
  { href: "/tech", nom: "Technicien", role: "Dicter un bon depuis son téléphone", pret: true },
  { href: "/bureau", nom: "Bureau", role: "Valider les cas douteux en un clic", pret: true },
  { href: "/preuve", nom: "Preuve", role: "50 vraies fiches de Lyon, comparées aux vraies factures", pret: true },
  // À remettre quand ses chiffres seront vérifiés :
  // { href: "/direction", nom: "Direction", role: "Voir l'argent perdu et ce qu'on récupère", pret: true },
];

export default function Accueil() {
  return (
    <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col px-5 pb-10 pt-12 sm:pt-24">
      <h1 className="font-titre text-7xl leading-none sm:text-8xl">Dicte</h1>
      <p className="mt-5 max-w-md text-xl text-pretty">
        Le technicien dit ce qu&apos;il a fait. Dicte prépare la facture, la garantie et la suite.
      </p>

      <AccueilGaranties />

      <nav aria-label="Écrans" className="mt-10">
        <ul className="border-t border-encre">
          {PORTES.map(({ href, nom, role, pret }) => {
            const contenu = (
              <>
                <span>
                  <span className="block font-titre text-3xl">{nom}</span>
                  <span className="text-gris">{role}</span>
                </span>
                {pret
                  ? <ArrowRight className="size-6 shrink-0 text-accent transition-transform group-hover:translate-x-1 motion-reduce:transition-none" aria-hidden />
                  : <span className="shrink-0 text-sm text-gris">Bientôt</span>}
              </>
            );
            const classe = "flex min-h-24 items-center justify-between gap-4 py-4";
            return (
              <li key={href} className="border-b border-trait">
                {pret ? <Link href={href} className={`group ${classe}`}>{contenu}</Link> : <div className={classe}>{contenu}</div>}
              </li>
            );
          })}
        </ul>
      </nav>

      <p className="mt-auto pt-12 text-sm text-gris">Brévane Froid &amp; Cuisine est une entreprise fictive. Projet réalisé au hackathon Kaoly, le 19 décembre 2026.{" "}
        <Link href="/confidentialite" className="whitespace-nowrap underline underline-offset-4">Confidentialité et mentions légales</Link>
      </p>
    </main>
  );
}
