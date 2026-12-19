# Exigences — 01 Données Paris + Lyon

**Pourquoi :** Paris (Sellsy, Sage, application) et Lyon (EBP, bons papier) n'ont jamais été fusionnés. Toutes les décisions
lisent les mêmes vues unifiées.
**Enjeu :** « real execution only » — chaque décision doit sortir des vraies données de Brévane.

## Exigence DON-1 — Charger sans perdre
1. **DON-1.1** LE SYSTÈME DOIT charger dans DuckDB (en mémoire) les fichiers : clients (2), contrats, parc, catalogue, stocks magasins et camions, garanties, interventions (Paris, Lyon, planifiées), pièces utilisées, factures (2), salariés, planning.
2. **DON-1.2** LE SYSTÈME DOIT gérer les formats lyonnais : séparateur `;`, BOM UTF-8, nombres français (`1 140,00`), dates `jj/mm/aaaa` et `jj/mm/aa`, durées `0h34` ou minutes (réutiliser `examples/load_data.py` du dépôt officiel).
3. **DON-1.3** LE SYSTÈME DOIT stocker tous les montants en centimes entiers.

## Exigence DON-2 — Vues unifiées
1. **DON-2.1** LE SYSTÈME DOIT exposer une vue `clients` (Paris + Lyon) : `ref, nom, enseigne, ville, agence, siret_normalise`.
2. **DON-2.2** LE SYSTÈME DOIT exposer une vue `interventions` (Paris + Lyon) : `id, agence, date, client_ref, equipement_id, materiel_texte, type, resultat, duree_sur_site_min, technicien, texte`.
3. **DON-2.3** LE SYSTÈME DOIT exposer une vue `factures` (Paris + Lyon) : `numero, agence, date, client_ref, intervention_id, nature, montant_ht_cents`.
4. **DON-2.4** LE SYSTÈME DOIT exposer `contrat_actif(client_ref, equipement_id, date)` qui renvoie le contrat qui couvre la machine (Paris : `parc.contrat_id`) ou, à défaut, le client (Lyon) à cette date, avec sa formule.
5. **DON-2.5** LE SYSTÈME DOIT résoudre un technicien par matricule ou par initiales **et** site (les initiales ne sont pas uniques).

## Exigence DON-3 — Le jour de la démo
1. **DON-3.1** LE SYSTÈME DOIT fournir la liste des techniciens et, pour un technicien et une date de la semaine du 1er au 5 décembre 2026, ses visites planifiées (`interventions_planifiees.csv`).
