import type { Metadata } from "next";
import Link from "next/link";
import { Effacer } from "./effacer";

export const metadata: Metadata = { title: "Confidentialité et mentions légales · Dicte" };

const CONTACT = "https://github.com/brigitte00794/Team30/issues";

function Partie({ titre, children }: { titre: string; children: React.ReactNode }) {
  return (
    <section className="mt-9">
      <h2 className="font-titre text-[28px] leading-tight">{titre}</h2>
      <div className="mt-2 space-y-3 [&_a]:underline [&_a]:underline-offset-4 [&_ul]:list-disc [&_ul]:space-y-1.5 [&_ul]:pl-5">{children}</div>
    </section>
  );
}

export default function Page() {
  return (
    // Les deux langues sont écrites ici : le bouton FR / EN ne retraduit pas cette page.
    <main data-langue className="mx-auto w-full max-w-2xl px-5 pb-16 pt-8 text-[17px] leading-relaxed">
      <Link href="/" className="font-titre text-[28px] leading-none">Dicte</Link>
      <h1 className="mt-8 font-titre text-[44px] leading-[1.05] text-balance">Confidentialité et mentions légales</h1>
      <p className="mt-4 text-gris">Mis à jour le 19 décembre 2026 · <a href="#english" className="underline underline-offset-4">English version</a></p>

      <p className="mt-6 rounded-carte border border-encre bg-carte p-5">
        <strong>Ce site est une démonstration ouverte à tous.</strong> Les bons que vous envoyez sont visibles par les autres visiteurs, dans l&apos;écran Bureau. N&apos;y mettez aucune information personnelle réelle.
      </p>

      <Partie titre="Qui nous sommes">
        <p>Dicte est un prototype créé par l&apos;Équipe 30 pendant le hackathon Kaoly, à Paris, le 19 décembre 2026. L&apos;Équipe 30 est responsable du traitement des données décrites ici.</p>
        <p>Brévane Froid &amp; Cuisine, ses clients et ses salariés sont fictifs. Aucun message n&apos;est envoyé à qui que ce soit.</p>
      </Partie>

      <Partie titre="Les données utilisées">
        <ul>
          <li><strong>Votre voix</strong>, si vous touchez le micro. Votre navigateur la transforme en texte. Nous ne recevons et ne gardons aucun enregistrement. Selon le navigateur, le son peut être traité par son éditeur, par exemple Google pour Chrome ou Apple pour Safari.</li>
          <li><strong>Le texte du bon</strong>, vos réponses et les décisions qui en découlent.</li>
          <li><strong>Votre adresse IP</strong>, pour limiter les envois abusifs et faire fonctionner le site.</li>
          <li><strong>Deux réglages gardés sur votre appareil</strong> : le technicien choisi et la langue.</li>
        </ul>
        <p>Pas de publicité, pas de mesure d&apos;audience, pas de cookie de suivi. C&apos;est pourquoi aucun bandeau de cookies ne s&apos;affiche.</p>
        <Effacer />
      </Partie>

      <Partie titre="Pourquoi et sur quelle base">
        <p>Le texte sert à remplir le bon et à préparer les décisions que vous demandez. Vous décidez de l&apos;envoyer, et vous pouvez écrire au lieu de dicter. L&apos;adresse IP est utilisée dans notre intérêt légitime à protéger le service.</p>
      </Partie>

      <Partie titre="Le rôle de l'intelligence artificielle">
        <p>L&apos;IA peut servir à comprendre le texte. Les montants sont calculés par des règles écrites, jamais par l&apos;IA. Les cas douteux sont soumis à une personne, et toute décision peut être corrigée ou refusée.</p>
      </Partie>

      <Partie titre="Qui y a accès, et combien de temps">
        <ul>
          <li><strong>Vercel</strong> héberge le site et <strong>Railway</strong> héberge le service de calcul.</li>
          <li><strong>Meta</strong> reçoit le texte du bon quand la lecture par IA est active.</li>
          <li>Ces sociétés sont américaines : des données peuvent être traitées hors de l&apos;Union européenne.</li>
          <li>Les bons restent en mémoire et disparaissent au redémarrage du service. Ils ne sont pas enregistrés dans une base durable. Les hébergeurs gardent leurs journaux techniques selon leurs propres règles.</li>
        </ul>
        <p>Nous ne vendons aucune donnée.</p>
      </Partie>

      <Partie titre="Vos droits">
        <p>Vous pouvez demander l&apos;accès à vos données, leur correction, leur effacement, la limitation de leur usage ou vous y opposer. Écrivez-nous sur <a href={CONTACT}>la page du projet</a>. Cette page est publique : indiquez seulement votre demande, sans information personnelle.</p>
        <p>Vous pouvez aussi adresser une réclamation à la <a href="https://www.cnil.fr/fr/plaintes">CNIL</a>.</p>
      </Partie>

      <Partie titre="Mentions légales">
        <p>Éditeur : Équipe 30, hackathon Kaoly 2026. Projet non commercial.</p>
        <p>Hébergement : Vercel Inc. et Railway Corporation, États-Unis.</p>
      </Partie>

      <section id="english" lang="en" className="mt-14 scroll-mt-4 border-t border-encre pt-8">
        <h2 className="font-titre text-[36px] leading-tight">Privacy, in short</h2>
        <div className="mt-3 space-y-3">
          <p><strong>This is a public demo.</strong> Reports you send can be seen by other visitors on the Back office screen. Do not enter real personal information.</p>
          <ul className="list-disc space-y-1.5 pl-5">
            <li>Dicte is a non-commercial prototype built by Team 30 at the Kaoly hackathon. The company, its customers and its staff are fictional.</li>
            <li>Your browser turns speech into text. We never receive or store audio. The browser vendor may process the sound.</li>
            <li>We process the report text, your answers, and your IP address to prevent abuse. Your device keeps the chosen technician and language.</li>
            <li>No advertising, no analytics, no tracking cookies.</li>
            <li>AI may read the text. Written rules calculate every amount, and a person reviews unclear cases.</li>
            <li>Vercel and Railway host the service. Meta receives the report text when AI reading is on. Data may be processed outside the European Union.</li>
            <li>Reports stay in memory and disappear when the service restarts.</li>
            <li>To access, correct or erase your data, contact us on <a href={CONTACT} className="underline underline-offset-4">the project page</a>, which is public. You can also complain to the <a href="https://www.cnil.fr/en" className="underline underline-offset-4">CNIL</a>.</li>
          </ul>
        </div>
      </section>
    </main>
  );
}
