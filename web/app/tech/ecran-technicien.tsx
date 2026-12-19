"use client";

import { useState } from "react";
import { ChoixTechnicien } from "@/components/tech/choix-technicien";
import { Conversation } from "@/components/tech/conversation";
import { MaJournee } from "@/components/tech/ma-journee";
import { useTechnicienMemorise } from "@/lib/memoire";
import type { Visite } from "@/lib/types";

/** Écran du technicien : qui suis-je → ma journée → le bon d'une visite (spec 12). */
export function EcranTechnicien() {
  const [technicien, memoriser] = useTechnicienMemorise();
  const [ouvert, setOuvert] = useState<{ visite: Visite | null } | null>(null);

  // Rendu serveur : on ne sait pas encore qui tient le téléphone.
  if (technicien === undefined) return <div className="flex-1" aria-busy="true" />;
  if (technicien === null) return <ChoixTechnicien onChoix={memoriser} />;
  if (ouvert === null) {
    return <MaJournee technicien={technicien} onOuvrir={(visite) => setOuvert({ visite })} onChanger={() => memoriser(null)} />;
  }
  return (
    <Conversation
      key={ouvert.visite?.planif_id ?? "autre"}
      technicien={technicien}
      visite={ouvert.visite}
      onJournee={() => setOuvert(null)}
    />
  );
}
