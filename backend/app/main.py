from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.endpoints import router as api_router
from backend.app.db.session import SessionLocal
from backend.app.db.init_data import init_initial_data
from backend.app.services.docker_manager import docker_service
from alembic.config import Config
from alembic import command

import logging
import os

# Configurazione logging
log_level_str = os.getenv("LOG_LEVEL", "WARNING").upper()
log_level = getattr(logging, log_level_str, logging.WARNING)

logging.basicConfig(
    level=log_level,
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
    # Il file alembic.ini è ora nella root del container (/app/alembic.ini)
    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")

@app.on_event("startup")
def on_startup():
    run_migrations()
    
    db = SessionLocal()
    try:
        # Carica i dati iniziali se mancano
        init_initial_data(db)
        # Inizializza i worker docker per i servizi esistenti
        docker_service.initialize_workers(db)
    finally:
        db.close()

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"status": "Uptime Monitor API is running"}
