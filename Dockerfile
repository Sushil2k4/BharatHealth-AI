FROM node:24-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ .
RUN npm run build

FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HUB_DISABLE_TELEMETRY=1 HF_HUB_DISABLE_XET=1 ANONYMIZED_TELEMETRY=False
RUN useradd --create-home --uid 1000 app && mkdir /work && chown app /work
WORKDIR /work
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
USER app
COPY --chown=app src/__init__.py src/corpus.py src/supplement.py src/search.py src/
COPY --chown=app data/manifest.json data/phase4.json data/phase5.json data/phase6.json data/
RUN python -m src.corpus && python -m src.supplement && python -m src.search
COPY --chown=app src src
COPY --chown=app reports reports
COPY --from=web --chown=app /web/dist frontend/dist
ENV HF_HUB_OFFLINE=1
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)"
CMD ["uvicorn","src.api:app","--host","0.0.0.0","--port","8000","--no-access-log"]
