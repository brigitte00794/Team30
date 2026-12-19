import type { Metadata } from "next";
import { EcranDirection } from "@/components/direction/ecran-direction";

export const metadata: Metadata = { title: "Direction · Dicte" };

export default function Page() {
  return <EcranDirection />;
}
