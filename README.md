# Uptime Monitor

## Description
Professional tool for monitoring the uptime of web services, FTP, SSH, databases, and more.
Composed of a FastAPI backend, Angular frontend, and containerized background workers.

## Architecture
- **Backend**: FastAPI with PostgreSQL. Manages configuration and aggregates check data.
- **Frontend**: Angular dashboard with historical charts.
- **Workers**: Independent Docker containers for each monitored service.

## Prerequisites
- Docker and Docker Compose
- uv (Python package manager) - *for local development*
- Python 3.11+ - *for local development*
- Node.js & Angular CLI - *for frontend development*

## Installation
The easiest way to start the entire stack (Frontend, Backend, Database) is using Docker Compose.
For detailed instructions, please refer to [INSTALL.md](INSTALL.md).

```bash
docker-compose up -d --build
```

The application will be accessible at the following addresses:
- **Frontend**: `http://localhost` (Port 80)
- **Backend (API)**: `http://localhost:8000`
- **Database**: `localhost:5432`

Default credentials:
- **Admin User**: `admin` / **Password**: `admin`
- **Database**: `uptime_db` with TimescaleDB extension enabled.

## Docker Host Configuration (Worker Connection)
The backend must be able to communicate with a Docker daemon to start workers. 
When adding a new service, if the corresponding worker image is not present on the configured host, the system will automatically attempt to build it using the Dockerfiles in `docker/workers/`.

For more details on connecting to local or remote Docker hosts, see [INSTALL.md](INSTALL.md).

## Supported Protocols
Each protocol has its own dedicated worker in `docker/workers/`:
- **HTTP**: `http_worker.py` (Default port: 80)
- **FTP**: `ftp_worker.py` (Default port: 21)
- **SSH**: `ssh_worker.py` (Default port: 22)
- **Ping**: `ping_worker.py` (TCP check on default port: 80)
- **LDAP**: `ldap_worker.py` (Default port: 389)
- **MySQL**: `mysql_worker.py` (Default port: 3306)
- **PostgreSQL**: `postgresql_worker.py` (Default port: 5432)

## Database
The database is PostgreSQL with the **TimescaleDB** extension for efficient management of time-series data (hypertables).
It is automatically initialized via `backend/db/init.sql` when using Docker Compose.

## Development

### PyCharm Configuration
For an optimal development experience in PyCharm:
1. **Python Interpreter**:
   - Run `uv sync` in the project root.
   - In PyCharm: `Settings` > `Project` > `Python Interpreter` > Select `.venv/Scripts/python.exe`.
2. **Run/Debug Configuration**:
   - An automatic configuration is included in `.idea/runConfigurations/Backend.xml`.
   - If it doesn't appear, create a new **FastAPI** configuration:
     - **Application File**: `backend/app/main.py`
     - **Working Directory**: Project root (`uptimeMonitor`)
     - **Environment Variables**: Ensure `PYTHONPATH` includes the project root.

### Running Manually
- **Backend**: `uv run uvicorn backend.app.main:app --reload`
- **Frontend**: `cd frontend && npm install && ng serve`
