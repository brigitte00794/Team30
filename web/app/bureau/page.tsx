import type { Metadata } from "next";
import { EcranBureau } from "@/components/bureau/ecran-bureau";

export const metadata: Metadata = { title: "Bureau · Dicte" };

export default function Page() {
  return <EcranBureau />;
}
