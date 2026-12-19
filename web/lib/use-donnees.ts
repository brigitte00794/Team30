"use client";

import { useCallback, useEffect, useEffectEvent, useState } from "react";

export type EtatDonnees<T> =
  | { statut: "chargement" }
  | { statut: "pret"; donnees: T }
  | { statut: "erreur"; message: string };

/**
 * Charge une donnée du serveur au montage, puis à chaque changement de `cle` ou sur `recharger()`.
 * `derniere` garde la dernière réponse reçue : l'écran ne clignote pas pendant un rechargement.
 */
export function useDonnees<T>(charger: () => Promise<T>, cle: string) {
  const [essai, setEssai] = useState(0);
  const demande = `${cle}#${essai}`;
  const [resultat, setResultat] = useState<{ demande: string; etat: EtatDonnees<T> } | null>(null);
  const [derniere, setDerniere] = useState<T | undefined>(undefined);
  const lancer = useEffectEvent(charger);

  useEffect(() => {
    let actif = true;
    lancer().then(
      (donnees) => {
        if (!actif) return;
        setResultat({ demande, etat: { statut: "pret", donnees } });
        setDerniere(donnees);
      },
      (erreur: unknown) => {
        if (!actif) return;
        const message = erreur instanceof Error ? erreur.message : "Une erreur est survenue. Réessayez.";
        setResultat({ demande, etat: { statut: "erreur", message } });
      },
    );
    // Réponse arrivée après un changement de clé ou un démontage : ignorée.
    return () => {
      actif = false;
    };
  }, [demande]);

  const recharger = useCallback(() => setEssai((n) => n + 1), []);
  const etat: EtatDonnees<T> = resultat?.demande === demande ? resultat.etat : { statut: "chargement" };
  return { etat, derniere, recharger };
}
