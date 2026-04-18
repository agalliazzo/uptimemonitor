# Installation Guide

This guide provides detailed instructions for installing and configuring **Uptime Monitor** using Docker.

## 1. Prerequisites

Before starting, ensure you have the following installed on your host machine:
- **Docker** (Engine 20.10+)
- **Docker Compose** (V2 recommended)

## 2. Environment Configuration

The application uses environment variables for configuration. A template file `.env.example` is provided in the root directory.

1. Copy the example file to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and configure the following parameters:
   - **Database**: Set `POSTGRES_USER` and `POSTGRES_PASSWORD`.
   - **Backend Security**: Update `SECRET_KEY` with a strong random string.
   - **API URLs**:
     - `WORKER_API_URL`: The URL used by workers to report status back to the backend. If workers are on the same host, use the host's IP address.
     - `FRONTEND_API_URL`: The URL used by your browser to communicate with the backend API.

## 3. Deployment with Docker Compose

To start all services (Database, Backend, and Frontend), run:

```bash
docker-compose up -d --build
```

### Services Overview:
- **Frontend**: Accessible at `http://localhost:80` (unless changed in `docker-compose.yml`).
- **Backend API**: Accessible at `http://localhost:8000`.
- **Database**: PostgreSQL/TimescaleDB on port `5432`.

## 4. Initial Setup

### Admin Access
1. Navigate to the frontend dashboard.
2. Click on the **Admin** button.
3. Login with default credentials:
   - **Username**: `admin`
   - **Password**: `admin`
   - *Note: It is highly recommended to change the password or create a new admin user immediately after first login.*

### Docker Host Configuration
For the system to start monitoring workers, the backend needs to connect to a Docker daemon.

1. Go to **Admin** -> **Docker Configuration**.
2. **Local Socket (Linux/Unix)**:
   - **Connection Type**: `unix://`
   - **Socket Path**: `/var/run/docker.sock`
   - *Ensure the `/var/run/docker.sock` is mapped in your `docker-compose.yml` (default).*
3. **Remote/TCP (Windows/Remote Host)**:
   - **Connection Type**: `tcp://`
   - **Host**: IP address of the Docker host.
   - **Port**: Typically `2375` (ensure the Docker API is exposed).

## 5. Adding Monitored Services

1. In the Admin area, go to the **Services** tab.
2. Click **Add Service**.
3. Fill in the details (Hostname, Protocol, Refresh interval).
4. Upon saving, the backend will automatically pull or build the required worker image and start a new container for that service.

## 6. Troubleshooting

### Workers not starting
- Check the **Docker Configuration** in the Admin panel.
- Ensure the backend container has permission to access the Docker socket or the remote TCP port is reachable.
- Check backend logs: `docker logs uptime-backend`.

### Database connection issues
- Ensure the `DATABASE_URL` in `.env` matches the credentials provided for the `db` service.
- Wait a few seconds for TimescaleDB to initialize on the first run.

### Missing Graphs
- Graphs require at least two data points to start showing trends.
- Check if workers are successfully reporting to the `WORKER_API_URL` defined in `.env`.
