-- Script di inizializzazione per PostgreSQL
-- Crea il database e l'utente con privilegi completi

-- Nota: Questo script dovrebbe essere eseguito da un utente con privilegi superuser (es. postgres)

-- Creazione dell'utente (se non esiste)
-- Nota: In Docker, se POSTGRES_USER e POSTGRES_PASSWORD sono settati, 
-- l'utente viene creato automaticamente. Questo script gestisce fallback o esecuzioni manuali.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_user WHERE usename = 'uptime_user') THEN
        EXECUTE format('CREATE USER uptime_user WITH PASSWORD %L', 'uptime_password');
    END IF;
END
$$;

-- Abilita l'estensione TimescaleDB
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

-- Assegnazione dei privilegi
GRANT ALL PRIVILEGES ON SCHEMA public TO uptime_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO uptime_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO uptime_user;

-- Creazione del tipo ENUM per i protocolli (corrisponde a ServiceProtocol in Python)
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'serviceprotocol') THEN
        CREATE TYPE serviceprotocol AS ENUM ('HTTP', 'HTTPS', 'FTP', 'SSH', 'PING', 'LDAP', 'MYSQL', 'POSTGRESQL');
    END IF;
END
$$;

-- Creazione del tipo ENUM per la visibilità dei servizi
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'servicevisibility') THEN
        CREATE TYPE servicevisibility AS ENUM ('PUBLIC', 'PRIVATE', 'TEAM');
    END IF;
END
$$;

-- Tabella teams
CREATE TABLE IF NOT EXISTS teams (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_teams_id ON teams (id);
CREATE INDEX IF NOT EXISTS ix_teams_name ON teams (name);

-- Tabella users
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active INTEGER DEFAULT 1,
    team_id INTEGER REFERENCES teams(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS ix_users_username ON users (username);
CREATE INDEX IF NOT EXISTS ix_users_id ON users (id);
CREATE INDEX IF NOT EXISTS ix_users_team_id ON users (team_id);

-- Tabella services
CREATE TABLE IF NOT EXISTS services (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    hostname VARCHAR(255) NOT NULL,
    ip VARCHAR(255),
    port INTEGER NOT NULL,
    protocol serviceprotocol DEFAULT 'PING',
    refresh INTEGER DEFAULT 60,
    timeout INTEGER DEFAULT 5,
    owner_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    visibility servicevisibility DEFAULT 'PUBLIC'
);

CREATE INDEX IF NOT EXISTS ix_services_id ON services (id);
CREATE INDEX IF NOT EXISTS ix_services_owner_id ON services (owner_id);

-- Tabella service_checks (Hypertable TimescaleDB)
CREATE TABLE IF NOT EXISTS service_checks (
    service_id INTEGER REFERENCES services(id) ON DELETE CASCADE,
    status INTEGER,
    latency FLOAT,
    timestamp timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL
);
-- Creazione hypertable (se timescale è installato)
DO $$
BEGIN
    PERFORM create_hypertable('service_checks', 'timestamp', if_not_exists => TRUE);
EXCEPTION
    WHEN OTHERS THEN
        RAISE NOTICE 'Could not create hypertable: %', SQLERRM;
END
$$;

CREATE INDEX IF NOT EXISTS ix_service_checks_timestamp ON service_checks (timestamp DESC);
CREATE INDEX IF NOT EXISTS ix_service_checks_service_id ON service_checks (service_id);

-- Tabella configurations
CREATE TABLE IF NOT EXISTS configurations (
    id SERIAL PRIMARY KEY,
    key VARCHAR(255) UNIQUE NOT NULL,
    value TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_configurations_key ON configurations (key);
CREATE INDEX IF NOT EXISTS ix_configurations_id ON configurations (id);

-- Inserimento dati iniziali
-- Password 'admin' (generata con bcrypt rounds=12)
INSERT INTO users (username, hashed_password, is_active) 
VALUES ('admin', '$2b$12$Ht/envGAIqYYAa.pNz45x.zaWL/tZ8mOGfN/a2CVaV9IvyGQwND1S', 1)
ON CONFLICT (username) DO NOTHING;

INSERT INTO configurations (key, value) VALUES 
('docker_conn_type', 'unix://'),
('docker_host', '/var/run/docker.sock'),
('docker_port', '')
ON CONFLICT (key) DO NOTHING;

-- Garantisce i permessi sulle tabelle all'utente uptime_user
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO uptime_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO uptime_user;
