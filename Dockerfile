FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HUB_DISABLE_TELEMETRY=1 HF_HUB_DISABLE_XET=1 ANONYMIZED_TELEMETRY=False
RUN useradd --create-home --uid 1000 app && mkdir /work && chown app /work
WORKDIR /work
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
USER app
COPY --chown=app src src
COPY --chown=app data/manifest.json data/manifest.json
RUN python -m src.corpus && python -m src.search
COPY --chown=app reports/summary.json reports/summary.json
COPY --chown=app .streamlit/config.toml .streamlit/config.toml
COPY --chown=app app.py .
ENV HF_HUB_OFFLINE=1
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health',timeout=4)"
CMD ["streamlit","run","app.py","--server.address=0.0.0.0","--server.port=8501"]
