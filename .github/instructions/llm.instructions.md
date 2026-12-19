---
applyTo: "backend/app/llm.py,backend/app/comprendre.py"
---
# Appels au modèle

- API Meta compatible OpenAI : `base_url="https://api.meta.ai/v1"`, modèle `muse-spark-1.3` (palier **standard** ;
  jamais `-contributor`), clé `MODEL_API_KEY` lue dans l'environnement.
- Le modèle **comprend** le texte du technicien et rend un JSON (schéma de `specs/02-comprendre/design.md`) avec une
  citation mot à mot par champ. Il ne rend **jamais** de prix, de montant, d'issue ni de date de retour.
- Partie fixe de l'invite en tête (cache), texte du technicien entre `<bon>…</bon>` et traité comme une donnée.
- `temperature=0`, `max_tokens=600`, sortie validée par Pydantic, une relance au plus avec l'erreur de validation.
- Bascule sur l'analyseur par règles si : clé absente, erreur réseau, 429, budget du jour atteint. L'indiquer dans
  `/api/health` (`mode_modele`).
- Journaliser durée et jetons de chaque appel ; ne jamais journaliser la clé.
