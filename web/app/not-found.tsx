import Link from "next/link";

export default function Introuvable() {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col justify-center px-5 py-16">
      <h1 className="font-titre text-5xl">Cette page n&apos;existe pas.</h1>
      <Link href="/" className="mt-6 inline-flex min-h-12 w-fit items-center rounded-lg bg-encre px-5 font-semibold text-papier">Retour à l&apos;accueil</Link>
    </main>
  );
}
