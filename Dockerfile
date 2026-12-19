# Dicte — image unique : API FastAPI + données Brévane (lecture seule).
# Le front sera ajouté ici (étape de construction Node) dès que son dossier est fixé.
FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ backend/
COPY data/ data/
# Railway fournit $PORT ; 8000 par défaut.
ENV PORT=8000
CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT}"]
