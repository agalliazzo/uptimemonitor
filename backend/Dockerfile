FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim

WORKDIR /app

# Installa le dipendenze di sistema necessarie per psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copia i file di configurazione di uv
COPY pyproject.toml uv.lock ./

# Installa le dipendenze del progetto
RUN uv sync --frozen --no-dev

# Copia il codice dell'applicazione e configurazioni
COPY backend/app/ ./backend/app/
COPY backend/alembic.ini ./alembic.ini
COPY backend/alembic/ ./alembic/
COPY backend/__init__.py ./backend/__init__.py

# Copia i dockerfile e le sorgenti per costruire le immagini dei workers
COPY docker/ ./docker/

# Espone la porta
EXPOSE 8000

# Avvia l'applicazione usando uv run
CMD ["uv", "run", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
