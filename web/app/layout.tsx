import type { Metadata, Viewport } from "next";
import { Instrument_Serif, Inter } from "next/font/google";
import { Langue } from "@/components/langue";
import { MAQUETTE } from "@/lib/api";
import "./globals.css";

// next/font télécharge les polices à la construction : aucun appel à Google depuis le navigateur.
const titre = Instrument_Serif({ variable: "--police-titre", weight: "400", subsets: ["latin"] });
const texte = Inter({ variable: "--police-texte", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Dicte : un vocal, toutes les décisions",
  // iPhone : pas de soulignement automatique des adresses et numéros dans les textes.
  formatDetection: { telephone: false, address: false, email: false, date: false },
  description: "Le technicien dit ce qu'il a fait. Dicte prépare la facture, la garantie et la suite.",
};

export const viewport: Viewport = { themeColor: "#f7f5f0" };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="fr" className={`${titre.variable} ${texte.variable} antialiased`}>
      <body className="flex h-dvh flex-col">
        {MAQUETTE && <p className="bg-encre px-4 py-1.5 text-center text-sm text-white">Données d&apos;exemple</p>}
        <Langue />
        {children}
      </body>
    </html>
  );
}
