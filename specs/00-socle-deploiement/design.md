# Design — 00 Socle et mise en ligne

```
dicte/                       (racine du fork)
  backend/app/
    main.py                  FastAPI, montage /api + StaticFiles(frontend/dist) avec repli index.html
    config.py                réglages (pydantic-settings) : MODEL_API_KEY, DICTE_AUJOURDHUI, DICTE_BUDGET_USD
    donnees.py   (01)  comprendre.py (02)  retrouver.py (03)
    decisions/   facture.py garantie.py piece.py fluides.py vente.py message.py (04–09)
    validation.py (10)  mesure.py (11)  llm.py (02)  limites.py (SOC-2.2)
  backend/tests/
  frontend/                  React + Vite + TypeScript + Tailwind (12–15)
  data/                      données officielles (déjà dans le fork)
  Dockerfile  railway.json (ou render.yaml)  pyproject.toml
```

## Dockerfile (deux étapes)
```dockerfile
FROM node:22-slim AS front
WORKDIR /f
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY backend/pyproject.toml backend/
RUN pip install --no-cache-dir fastapi uvicorn[standard] duckdb rapidfuzz pydantic-settings openai slowapi
COPY backend/ backend/
COPY data/ data/
COPY --from=front /f/dist frontend/dist
ENV PORT=8000
CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT}"]
```
- Railway : nouveau projet → déployer depuis le dépôt GitHub → variables `MODEL_API_KEY`, `DICTE_BUDGET_USD` → domaine public.
- Render : Web Service Docker, instance avec au moins 1 Go (l'offre gratuite à 512 Mo est trop juste et s'endort).
- Le front appelle `/api` en relatif : aucune URL en dur.

## Limites
`slowapi` : `20/minute` sur `POST /api/bons`. Compteur de dépense en mémoire alimenté par `usage` de chaque réponse modèle.

## Propriétés
- **P1** : `curl https://<url>/api/health` renvoie `ok: true` après déploiement (test manuel en navigation privée).
- **P2** : `grep -r "sk-\|MODEL_API_KEY=" .` ne trouve aucune valeur dans le dépôt.
