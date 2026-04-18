from sqlalchemy.orm import Session
from backend.app.models.models import User, Configuration, Service, Team, LdapConfig
from backend.app.core.security import get_password_hash
import logging

logger = logging.getLogger("uptime-monitor")

def init_initial_data(db: Session) -> None:
    # 1. Create admin user if it doesn't exist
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

    # 2. Create Docker configurations if they don't exist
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

    # 3. Create 2 example services
    google_dns = db.query(Service).filter(Service.name == "Google DNS Ping").first()
    if not google_dns:
        logger.info("Creating initial Google DNS Ping service...")
        google_dns = Service(
            name="Google DNS Ping",
            hostname="8.8.8.8",
            protocol="PING",
            port=53
        )
        db.add(google_dns)
        db.commit()

    cloudflare_dns = db.query(Service).filter(Service.name == "Cloudflare DNS Ping").first()
    if not cloudflare_dns:
        logger.info("Creating initial Cloudflare DNS Ping service...")
        cloudflare_dns = Service(
            name="Cloudflare DNS Ping",
            hostname="1.1.1.1",
            protocol="PING",
            port=53
        )
        db.add(cloudflare_dns)
        db.commit()

    # 4. Create a default team
    team = db.query(Team).filter(Team.name == "Default Team").first()
    if not team:
        logger.info("Creating initial Default Team...")
        team = Team(name="Default Team")
        db.add(team)
        db.commit()

    # 5. Create default LDAP configuration
    ldap_config = db.query(LdapConfig).first()
    if not ldap_config:
        logger.info("Creating initial LDAP configuration...")
        ldap_config = LdapConfig(enabled=0)
        db.add(ldap_config)
        db.commit()