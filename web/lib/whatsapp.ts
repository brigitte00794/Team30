const CLE = "dicte.wa";

/** Chiffres d'un numéro international (« +33 6 12… » → « 336 12… »), ou rien s'il n'en est pas un. */
export function numeroValide(brut: string): string {
  const chiffres = brut.replace(/\D/g, "").replace(/^00/, "");
  return /^[1-9]\d{7,14}$/.test(chiffres) ? chiffres : "";
}

/**
 * Pour la démo : ouvrir le site avec « #wa=<numéro> » retient le destinataire sur CET appareil seulement.
 * Le numéro n'est ni dans le code, ni envoyé au serveur (après le #). « #wa=0 » l'efface.
 */
export function retenirNumero(): void {
  const demande = /^#wa=(.+)$/.exec(window.location.hash);
  if (!demande) return;
  const numero = numeroValide(decodeURIComponent(demande[1]));
  try {
    if (numero) localStorage.setItem(CLE, numero);
    else localStorage.removeItem(CLE);
    window.alert(numero ? `WhatsApp : destinataire de démo enregistré (…${numero.slice(-2)})` : "WhatsApp : destinataire de démo effacé");
  } catch {
    // Stockage bloqué : WhatsApp demandera à qui envoyer, comme d'habitude.
  }
  window.history.replaceState(null, "", window.location.pathname + window.location.search);
}

export function numeroRetenu(): string {
  try {
    return numeroValide(localStorage.getItem(CLE) ?? "");
  } catch {
    return "";
  }
}

/**
 * Lien qui ouvre WhatsApp avec le message déjà écrit. Sans numéro, la personne choisit à qui l'envoyer.
 * Dans tous les cas, c'est elle qui appuie sur Envoyer.
 */
export function lienWhatsapp(brouillon: string, numero = ""): string {
  const texte = brouillon
    .replace(/\s*\[non envoyé[^\]]*\]\s*$/, "")
    .replace(/votre (.+) est réparé\(e\) ce \d{4}-\d{2}-\d{2}\./, "la réparation de votre $1 est terminée.");
  return `https://wa.me/${numero}?text=${encodeURIComponent(texte)}`;
}
