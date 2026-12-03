# nfl-sim web app. Code only: data/, .env and reports/ are mounted from the host
# (see deploy/docker-compose.yml), so rebuilding the image never touches them.
FROM python:3.15-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/src
WORKDIR /app

# Same package versions as the development machine.
COPY requirements.lock .
RUN pip install -r requirements.lock

# The package is used from /app/src (PYTHONPATH), not installed: it finds data/
# and .env relative to its own folder (/app).
COPY pyproject.toml ./
COPY src ./src
COPY app ./app
COPY config ./config
COPY scripts ./scripts
COPY tests ./tests
COPY .streamlit ./.streamlit

EXPOSE 8501
HEALTHCHECK --interval=60s --timeout=10s --start-period=120s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health', timeout=5)"
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501", \
     "--server.headless=true", "--server.fileWatcherType=none", "--browser.gatherUsageStats=false"]
