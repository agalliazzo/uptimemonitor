from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.endpoints import router as api_router
from backend.app.db.session import SessionLocal
from backend.app.services.docker_manager import docker_service
from alembic.config import Config
from alembic import command
import os

import logging

# Configurazione logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("uptime-monitor")

app = FastAPI(title="Uptime Monitor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def run_migrations():
    logger.info("Running database migrations...")
    # Percorso del file alembic.ini relativo alla root del progetto (o dove viene eseguito uvicorn)
    # Dato che uvicorn viene eseguito dalla root, alembic.ini è in backend/alembic.ini
    alembic_cfg = Config("backend/alembic.ini")
    command.upgrade(alembic_cfg, "head")

@app.on_event("startup")
def on_startup():
    run_migrations()
    # Inizializza i worker docker per i servizi esistenti
    db = SessionLocal()
    try:
        docker_service.initialize_workers(db)
    finally:
        db.close()

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"status": "Uptime Monitor API is running"}
