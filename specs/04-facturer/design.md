# Design — 04 Facturer

`backend/app/decisions/facture.py` — fonction pure, testable sans base ni modèle.

```python
TARIFS = {  # grille_tarifaire_2026.md, centimes HT
  "Gennevilliers": {"deplacement": 7900, "heure": 9200, "etancheite": 14500},
  "Vénissieux":    {"deplacement": 6900, "heure": 8600, "etancheite": 13500},
}
COUVERTURE = {  # conditions_contrats_2026.md — True = inclus (offert)
  None:        {"deplacement": False, "main_oeuvre": False, "pieces": False, "etancheite": False},
  "Essentiel": {"deplacement": True,  "main_oeuvre": False, "pieces": False, "etancheite": True},
  "Confort":   {"deplacement": True,  "main_oeuvre": True,  "pieces": False, "etancheite": True},
  "Premium":   {"deplacement": True,  "main_oeuvre": True,  "pieces": True,  "etancheite": True},
}
def heures_facturees(minutes: int) -> Fraction:   # demi-heure entamée, 1 h minimum
    return max(Fraction(1), Fraction(math.ceil(minutes / 30), 2))

def decider_facture(bon: Bon, res: Resolution, jour: date) -> Decision: ...
```

## Règles par type d'intervention
| Type | Déplacement | Main-d'œuvre | Pièces | Forfait |
|---|---|---|---|---|
| dépannage | hors contrat | hors contrat, Essentiel | hors contrat, Essentiel, Confort | — |
| retour (revisite) | jamais | hors contrat seulement | selon formule | — |
| contrôle d'étanchéité | — | — | — | hors contrat seulement |
| préventive, visite de devis | — | — | — | rien |
| client absent | hors contrat | — | — | — |

Majoration samedi / astreinte (+50 % sur la main-d'œuvre) : non suivie dans les données, non appliquée, mentionnée dans `/api/regles`.

## Clauses citées (exactes, à reprendre de `data/context-en/documents/`)
- « Breakdown repair: travel — included » (toutes formules) · « labor — billed / included » · « parts — billed / included »
- « When the technician has to come back … the return travel is never billed again. Return labor is only billed to out-of-contract customers. »
- « Labor billed per half-hour started, one-hour minimum. » · « Parts: catalog selling price »
- « a report that has not been invoiced six weeks after the service call is never invoiced »

## Exemple de contrôle (Vénissieux, hors contrat, 1 h 20 sur place, pompe à 214,30 € — prix fictif pour le test unitaire)
déplacement 69,00 + main-d'œuvre 1,5 h × 86,00 = 129,00 + pompe 214,30 → **412,30 € HT**. Même bon chez un Premium → 0 €,
trois lignes « offert » avec leur clause.

## Propriétés
- **P1** : Premium → total 0 pour tout dépannage ; Confort → total = pièces seulement.
- **P2** : retour → jamais de déplacement facturé.
- **P3** : `heures_facturees(20)=1`, `(61)=1,5`, `(90)=1,5`, `(91)=2`.
- **P4** : aucun flottant dans les montants (centimes entiers, `Fraction` pour les heures).
