"use client";

import { useState, useSyncExternalStore } from "react";
import { ChoixTechnicien } from "@/components/tech/choix-technicien";
import { Conversation } from "@/components/tech/conversation";
import { MaJournee } from "@/components/tech/ma-journee";
import { CAS_GARANTIE, TECHNICIEN_DU_CAS } from "@/lib/exemples";
import { useTechnicienMemorise } from "@/lib/memoire";
import type { Visite } from "@/lib/types";

/** /tech?cas=garantie : « Voir un vrai cas », depuis l'accueil. */
const casDemande = () => new URLSearchParams(window.location.search).get("cas") === "garantie";
const rien = () => () => {};

/** Écran du technicien : qui suis-je → ma journée → le bon d'une visite (spec 12). */
export function EcranTechnicien() {
  const [technicien, memoriser] = useTechnicienMemorise();
  const [ouvert, setOuvert] = useState<{ visite: Visite | null } | null>(null);

  const demande = useSyncExternalStore(rien, casDemande, () => false);
  const [cas, setCas] = useState<boolean | null>(null);

  // Rendu serveur : on ne sait pas encore qui tient le téléphone.
  if (technicien === undefined) return <div className="flex-1" aria-busy="true" />;
  if (cas ?? demande) {
    return <Conversation key="cas" technicien={TECHNICIEN_DU_CAS} visite={null} bonRejoue={CAS_GARANTIE.texte} onJournee={() => setCas(false)} />;
  }
  if (technicien === null) return <ChoixTechnicien onChoix={memoriser} />;
  if (ouvert === null) {
    return <MaJournee technicien={technicien} onOuvrir={(visite) => setOuvert({ visite })} onChanger={() => memoriser(null)} />;
  }
  return (
    <Conversation
      key={ouvert.visite?.planif_id ?? "autre"}
      technicien={technicien}
      visite={ouvert.visite}
      onCas={() => setCas(true)}
      onJournee={() => setOuvert(null)}
    />
  );
}
