from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.endpoints import router as api_router
from backend.app.db.session import init_db, SessionLocal
from backend.app.services.docker_manager import docker_service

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

@app.on_event("startup")
def on_startup():
    init_db()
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
