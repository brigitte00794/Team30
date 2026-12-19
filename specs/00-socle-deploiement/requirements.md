# Exigences — 00 Socle et mise en ligne

**Pourquoi :** une application qui ne tourne qu'en local est disqualifiée. Les jurés ouvrent une URL, sans connexion.
**Enjeu :** 35 points de démo sur l'URL en ligne. Mettre en ligne un squelette dans la première heure, pas à 17 h 20.

## Exigence SOC-1 — Une seule application en ligne
**Récit :** En tant que juré, je veux ouvrir l'URL et utiliser Dicte en un clic, sans rien installer.
1. **SOC-1.1** LE SYSTÈME DOIT servir l'API FastAPI sous `/api` et le front construit (Vite) sous `/`, depuis un seul service.
2. **SOC-1.2** LE SYSTÈME DOIT être déployé sur Railway ou Render à partir d'un `Dockerfile` à la racine, avec redéploiement à chaque push sur `main`.
3. **SOC-1.3** LE SYSTÈME DOIT être utilisable sans connexion ; les actions d'écriture (valider, corriger) restent ouvertes en démo mais sont journalisées.
4. **SOC-1.4** QUAND `/api/health` est appelé, LE SYSTÈME DOIT répondre `{ok, version, donnees_chargees, mode_modele}` en moins de 200 ms.

## Exigence SOC-2 — Secrets et budget
**Récit :** En tant qu'équipe, je veux qu'aucune clé ne fuie dans le dépôt public et que personne ne vide nos crédits.
1. **SOC-2.1** LE SYSTÈME DOIT lire `MODEL_API_KEY` uniquement depuis l'environnement de l'hébergeur ; aucun secret dans git.
2. **SOC-2.2** LE SYSTÈME DOIT limiter `/api/bons` à 20 requêtes par minute et par IP, et plafonner la dépense modèle de la journée (`DICTE_BUDGET_USD`, 20 $ par défaut).
3. **SOC-2.3** SI la clé est absente, le budget atteint ou l'API du modèle en échec, ALORS LE SYSTÈME DOIT basculer sur l'analyse par règles (spec 02) et l'indiquer dans `/api/health` (`mode_modele: "regles"`).

## Exigence SOC-3 — Démarrage rapide
1. **SOC-3.1** LE SYSTÈME DOIT charger les données au démarrage en moins de 60 secondes et répondre `donnees_chargees: false` tant que ce n'est pas fini.
2. **SOC-3.2** LE SYSTÈME DOIT tenir dans 1 Go de mémoire.
