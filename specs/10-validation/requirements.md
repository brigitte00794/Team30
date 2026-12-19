# Exigences — 10 Trois issues, file à valider, journal, export

**Pourquoi :** « tout seul » serait dangereux : une facture fausse envoyée à un client fait des dégâts. L'agent traite seul
les cas clairs ; l'assistante tranche les cas douteux en un clic.
**Enjeu :** la crédibilité devant le jury, et le taux de cas traités seuls comme indicateur.

## Exigence VAL-1 — Orchestrer les décisions
1. **VAL-1.1** QUAND un bon est compris et retrouvé, LE SYSTÈME DOIT appeler toutes les décisions (04 à 09) et renvoyer la liste dans la réponse de `POST /api/bons`.
2. **VAL-1.2** LE SYSTÈME DOIT attribuer le statut `auto` aux décisions `valide`, et `en_attente` aux décisions `a_valider` et `bloque`.
3. **VAL-1.3** LE SYSTÈME DOIT garder une décision `bloque` non approuvable tant que la condition qui bloque reste vraie.
4. **VAL-1.4** SI une décision lève une erreur, ALORS LE SYSTÈME DOIT la remplacer par une décision `a_valider` « erreur de calcul, à vérifier » et continuer les autres.

## Exigence VAL-2 — La file
1. **VAL-2.1** LE SYSTÈME DOIT exposer `GET /api/file` filtrable par statut et par type, trié par montant décroissant.
2. **VAL-2.2** LE SYSTÈME DOIT accepter `approuver`, `refuser` (motif obligatoire) et `corriger` (champs du bon : client, machine, pièce, durée) ; une correction recalcule toutes les décisions du bon.
3. **VAL-2.3** LE SYSTÈME DOIT journaliser chaque action (qui, quand, avant, après) dans une table en ajout seul.

## Exigence VAL-3 — Export
1. **VAL-3.1** LE SYSTÈME DOIT exporter en CSV les factures approuvées ou automatiques, au format proche d'EBP pour Vénissieux et de Sage pour Gennevilliers (numéro provisoire, date, client, réf. bon, HT, TVA 20 %, TTC).
2. **VAL-3.2** LE SYSTÈME DOIT ne jamais écrire dans les fichiers de `data/`.
