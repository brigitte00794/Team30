# Design — 03 Retrouver

```python
def retrouver(con, bon_brut: BonBrut, technicien: Technicien, jour: date, planif_id: str | None) -> Resolution: ...
# Resolution = {client, machine, pieces, contrat, candidats: {client: [...], machine: [...], pieces: [...]}, preuves}
```

## Algorithme
1. **Planning** : `interventions_planifiees` du technicien à `jour` → candidats prioritaires (bonus de score +0,2).
2. **Client** : `rapidfuzz.process.extract(mention, noms, scorer=fuzz.WRatio, limit=3)` sur `nom + enseigne + ville`
   normalisés (minuscules, sans accents, sans « SARL / SAS / le / la »). Index préparé au démarrage (5 400 clients).
3. **Machine** : parc du client ; score sur `type + marque + modele + localisation` ; mots du métier
   (`plonge|lave-vaisselle`, `chambre froide`, `vitrine`, `machine à glaçons`, `four`, `armoire`, `hotte`).
4. **Pièce** : famille (spec 02) + `catalogue.marque = machine.marque` ; sinon référence universelle (`-UNI-`) ; si plusieurs
   références restent, prendre la plus utilisée sur ce type de machine (`pieces_utilisees`) et marquer confiance 0,7.
5. **Contrat** : `contrat_actif(client_ref, equipement_id, jour)`.

## Seuils
Choix automatique si `score ≥ 0,85` et `score − deuxième ≥ 0,1`. Sinon `Question` (spec 02).

## Propriétés
- **P1** : avec `planif_id`, client et machine sont ceux de la visite (test sur 5 visites du 1er décembre).
- **P2** : deux clients aux noms proches → une question, jamais un choix silencieux.
