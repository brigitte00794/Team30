# Exigences — 17 Soumission et démo

**Pourquoi :** cinq éléments à déposer sur BuilderBase avant 17 h 30 ; vérification automatique du dépôt et de l'URL ;
3 minutes de démo et 2 minutes de questions en finale ; les deux coéquipiers doivent comprendre tout le code.
**Enjeu :** 35 + 10 points, et éviter les quatre causes de disqualification (local seulement, résultats en dur, code
antérieur à 10 h, incompréhension du code).

## Exigence SOU-1 — README pour le jury
1. **SOU-1.1** LE SYSTÈME DOIT avoir en tête du `README.md` le bloc du modèle officiel (`templates/CASE-STUDY-TEMPLATE.md`) : nom d'équipe, membres, URL en ligne, lien de démo, schéma d'orchestration.
2. **SOU-1.2** LE SYSTÈME DOIT présenter les faits découverts dans les données (« la présidente dit… / les données montrent… ») avec les chiffres lus sur `/api/direction` au moment du dépôt.
3. **SOU-1.3** LE SYSTÈME DOIT expliquer « tester en 60 secondes » : ouvrir l'URL → Technicien → choisir un exemple → voir les cartes.
4. **SOU-1.4** LE SYSTÈME DOIT créditer les bibliothèques, le modèle Meta, et dire honnêtement que les specs ont été écrites ce matin avec un assistant IA et le code avec Copilot.

## Exigence SOU-2 — Schéma d'orchestration IA (10 points)
1. **SOU-2.1** LE SYSTÈME DOIT inclure un diagramme Mermaid qui montre comment l'équipe a travaillé avec l'IA : exploration des données, specs, répartition des deux coéquipiers, agents de code, modèle à l'exécution, vérification des chiffres contre les CSV, déploiement.
2. **SOU-2.2** LE SYSTÈME DOIT inclure un second diagramme du flux du produit (vocal → comprendre → retrouver → décider → valider), sans aucune copie de prompt.

## Exigence SOU-3 — Preuve et dépôt
1. **SOU-3.1** LE SYSTÈME DOIT passer `python3 scripts/check_submission.py --url <URL>` sans erreur (attention : il signale toute URL `localhost` écrite dans le code, y compris dans `vite.config.ts`).
2. **SOU-3.2** LE SYSTÈME DOIT avoir une vidéo de démo d'environ 2 minutes, publique sans demande d'accès, tournée sur l'URL en ligne.
3. **SOU-3.3** LE SYSTÈME DOIT être déposé sur BuilderBase à 17 h 15 au plus tard (5 éléments), après un test en navigation privée.

## Exigence SOU-4 — Finale
1. **SOU-4.1** LE SYSTÈME DOIT avoir un déroulé de 3 minutes (accroche, démo en direct, valeur, vision) et des réponses de 20 secondes aux questions probables.
2. **SOU-4.2** LE SYSTÈME DOIT avoir été relu par chacun : Stéphane présente le front, Brigitte le back, pendant 10 minutes avant 17 h.
