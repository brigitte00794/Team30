# Exigences — 09 Décision 7 : prévenir le client

**Pourquoi :** la moitié des appels au service client demandent « quand arrive le technicien ? » ; un appel sur trois est
perdu le lundi matin.
**Enjeu :** moins d'appels entrants sans recruter. **Règle du hackathon : ne jamais contacter une personne de la base.**

## Exigence MSG-1 — Brouillon seulement
1. **MSG-1.1** LE SYSTÈME DOIT préparer un message court en français pour le client, selon l'issue : réparé ; pièce commandée et retour à planifier ; devis en préparation.
2. **MSG-1.2** LE SYSTÈME DOIT afficher le message comme brouillon avec la mention « non envoyé (données fictives) » et ne déclencher aucun envoi (ni SMS, ni courriel, ni WhatsApp).
3. **MSG-1.3** LE SYSTÈME DOIT rédiger le message à partir d'un gabarit ; le modèle peut seulement en adoucir la forme, sans ajouter de date ni de montant.
4. **MSG-1.4** LE SYSTÈME DOIT rendre la décision `a_valider` : un humain envoie (front office).
