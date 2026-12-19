/**
 * Lien qui ouvre WhatsApp avec le message déjà écrit. Aucun numéro dans le lien :
 * c'est la personne qui choisit à qui l'envoyer, et qui appuie sur Envoyer.
 */
export function lienWhatsapp(brouillon: string): string {
  const texte = brouillon
    .replace(/\s*\[non envoyé[^\]]*\]\s*$/, "")
    .replace(/votre (.+) est réparé\(e\) ce \d{4}-\d{2}-\d{2}\./, "la réparation de votre $1 est terminée.");
  return `https://wa.me/?text=${encodeURIComponent(texte)}`;
}
