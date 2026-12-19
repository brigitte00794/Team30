# Design — 09 Message client

`backend/app/decisions/message.py`
```python
GABARITS = {
  "resolu": "Bonjour, votre {machine} est réparé(e) ce {jour}. Bonne journée, l'équipe Brévane.",
  "piece_a_commander": "Bonjour, nous avons diagnostiqué votre {machine}. La pièce est commandée ; nous vous rappelons pour fixer le retour.",
  "devis_a_faire": "Bonjour, suite à notre passage, nous préparons un devis pour votre {machine}. Vous le recevrez sous 48 h.",
}
```
Aucun connecteur d'envoi n'est codé. La carte affiche un bouton « Copier » et la mention « non envoyé ».

## Propriété
- **P1** : aucun appel réseau sortant hors `api.meta.ai` dans tout le module (test qui patche `httpx` et vérifie).
