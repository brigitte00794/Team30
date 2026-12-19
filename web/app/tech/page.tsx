import type { Metadata } from "next";
import { EcranTechnicien } from "./ecran-technicien";

export const metadata: Metadata = { title: "Technicien · Dicte" };

export default function Page() {
  return <EcranTechnicien />;
}
