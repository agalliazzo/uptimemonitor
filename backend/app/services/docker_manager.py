import os
import docker
import logging
from sqlalchemy.orm import Session
from backend.app.models.models import Service, ServiceProtocol, Configuration

logger = logging.getLogger("uptime-monitor")
DOCKER_IMAGE_PREFIX = "uptime-worker-"

class DockerService:
    def __init__(self):
        self._client = None
        self._last_host = None

    def get_client(self, db: Session):
        conn_type = db.query(Configuration).filter(Configuration.key == "docker_conn_type").first()
        host = db.query(Configuration).filter(Configuration.key == "docker_host").first()
        port = db.query(Configuration).filter(Configuration.key == "docker_port").first()
        
        type_val = conn_type.value if conn_type else "unix://"
        host_val = host.value if host else "/var/run/docker.sock"
        port_val = port.value if port else ""
        
        if type_val == "tcp://":
            full_url = f"tcp://{host_val}"
            if port_val:
                full_url += f":{port_val}"
        else:
            full_url = f"unix://{host_val}" if not host_val.startswith("unix://") else host_val
            
        if self._client and self._last_host == full_url:
            return self._client
            
        try:
            logger.info(f"Connecting to Docker host: {full_url}")
            self._client = docker.DockerClient(base_url=full_url)
            self._last_host = full_url
            return self._client
        except Exception as e:
            logger.error(f"Error connecting to Docker host {full_url}: {e}")
            self._client = None
            return None

    def build_worker_image(self, protocol: str, db: Session):
        client = self.get_client(db)
        if not client:
            return False
            
        image_name = f"{DOCKER_IMAGE_PREFIX}{protocol.lower()}"
        dockerfile_path = f"docker/workers/Dockerfile.{protocol.lower()}"
        
        if not os.path.exists(dockerfile_path):
            logger.error(f"Dockerfile not found: {dockerfile_path}")
            return False
            
        try:
            logger.info(f"Building image {image_name}...")
            # Usiamo la directory dei worker come contesto di build
            build_context = os.path.dirname(os.path.abspath(dockerfile_path))
            result = client.images.build(
                path=build_context,
                dockerfile=os.path.basename(dockerfile_path),
                tag=image_name,
                rm=True
            )
            logger.info(f"Image {image_name} built successfully.")
            return True
        except Exception as e:
            logger.error(f"Error building image {image_name}: {e}")
            return False

    def create_worker(self, service: Service, db: Session):
        client = self.get_client(db)
        if not client:
            return
        
        image_name = f"{DOCKER_IMAGE_PREFIX}{service.protocol.lower()}"
        
        # Verifica se l'immagine esiste, altrimenti prova a buildarla
        try:
            client.images.get(image_name)
        except docker.errors.ImageNotFound:
            if not self.build_worker_image(service.protocol, db):
                return

        container_name = f"uptime-worker-{service.id}"
        
        # Rimuove il container se esiste già
        try:
            existing = client.containers.get(container_name)
            existing.remove(force=True)
        except docker.errors.NotFound:
            pass
            
        env = {
            "SERVICE_ID": str(service.id),
            "HOSTNAME": service.hostname,
            "PORT": str(service.port),
            "REFRESH": str(service.refresh),
            "TIMEOUT": str(service.timeout),
            "API_URL": os.getenv("WORKER_API_URL") or os.getenv("INTERNAL_API_URL", "http://backend:8000/api/v1/worker/check")
        }
        
        try:
            client.containers.run(
                image_name,
                detach=True,
                name=container_name,
                environment=env,
                restart_policy={"Name": "no"}
            )
            logger.info(f"Worker for service {service.id} started.")
        except Exception as e:
            logger.error(f"Error starting container for service {service.id}: {e}")

    def initialize_workers(self, db: Session):
        services = db.query(Service).all()
        for service in services:
            self.create_worker(service, db)

    def remove_worker(self, service_id: int, db: Session):
        client = self.get_client(db)
        if not client:
            return
        container_name = f"uptime-worker-{service_id}"
        try:
            container = client.containers.get(container_name)
            container.remove(force=True)
        except docker.errors.NotFound:
            pass

docker_service = DockerService()
