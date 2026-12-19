# Design — 06 Pièce et retour

`backend/app/decisions/piece.py`

```python
def decider_piece(con, bon: Bon, res: Resolution, technicien: Technicien, jour: date) -> Decision | None: ...
```
1. Camion : `stock_vehicules WHERE technicien = :matricule AND ref = :ref AND quantite > 0`.
2. Magasin de l'agence : `stock_magasins.stock_gennevilliers | stock_venissieux` ; « à commander » si 0 ou `≤ seuil_reappro`.
3. Kit : `quantite_cible_kit = 0` et `count(*) ≥ 3` dans `pieces_utilisees ⋈ interventions` du technicien sur 12 mois.
4. Retour : objet `{client_ref, equipement_id, piece_attendue, priorite, origine: bon_id}` ; `brouillon` = phrase pour le
   planificateur (« Retour à planifier chez … dès réception de … »).
Clause : « the return travel is never billed again » (`conditions_contrats_2026.md`).

## Propriétés
- **P1** : pièce présente dans le camion → action « dans ton camion », pas de retour.
- **P2** : pièce absente partout → « à commander » et issue `a_valider`.
