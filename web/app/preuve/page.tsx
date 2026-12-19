import type { Metadata } from "next";
import Link from "next/link";
import { Preuve } from "@/components/preuve";

export const metadata: Metadata = { title: "Preuve · Dicte" };

export default function Page() {
  return (
    <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col px-5 pb-10 pt-12 sm:pt-20">
      <Link href="/" className="text-gris underline underline-offset-4">Retour à l&apos;accueil</Link>
      <h1 className="mt-6 font-titre text-6xl leading-none sm:text-7xl">La preuve</h1>
      <p className="mt-5 text-xl text-pretty">
        50 vraies fiches papier de Lyon, tirées au hasard. Dicte lit chaque fiche et chiffre l&apos;intervention. On compare avec la facture que Brévane a vraiment émise.
      </p>
      <p className="mt-3 text-gris text-pretty">
        Le client, la machine et le type de visite sont connus, comme sur le téléphone du technicien. Tout est recalculé en direct par le serveur.
      </p>
      <Preuve />
    </main>
  );
}
