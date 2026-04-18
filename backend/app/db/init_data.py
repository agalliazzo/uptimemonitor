from sqlalchemy.orm import Session
from backend.app.models.models import User, Configuration
from backend.app.core.security import get_password_hash
import logging

logger = logging.getLogger("uptime-monitor")

def init_initial_data(db: Session) -> None:
    # 1. Crea utente admin se non esiste
    admin_user = db.query(User).filter(User.username == "admin").first()
    if not admin_user:
        logger.info("Creating initial admin user...")
        # Password 'admin'
        hashed_password = get_password_hash("admin")
        admin_user = User(
            username="admin",
            hashed_password=hashed_password,
            is_active=1
        )
        db.add(admin_user)
        db.commit()
    else:
        logger.info("Admin user already exists.")

    # 2. Crea configurazioni Docker se non esistono
    configs = {
        "docker_conn_type": "unix://",
        "docker_host": "/var/run/docker.sock",
        "docker_port": ""
    }

    for key, value in configs.items():
        config = db.query(Configuration).filter(Configuration.key == key).first()
        if not config:
            logger.info(f"Creating initial configuration: {key}...")
            config = Configuration(key=key, value=value)
            db.add(config)
            db.commit()
