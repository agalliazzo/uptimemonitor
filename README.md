# Uptime Monitor

## Descrizione
Strumento professionale per il monitoraggio dell'uptime di servizi web, FTP, SSH, database e altro.
Composto da un backend FastAPI, frontend Angular e background worker containerizzati.

## Architettura
- **Backend**: FastAPI con PostgreSQL. Gestisce la configurazione e aggrega i dati dei check.
- **Frontend**: Angular dashboard con grafici storici.
- **Workers**: Container Docker indipendenti per ogni servizio monitorato.

## Requisiti
- Docker e Docker Compose
- uv (Python package manager)
- Python 3.11+
- Node.js & Angular CLI (per sviluppo frontend)

## Configurazione Docker Host
All'aggiunta di un nuovo servizio, se l'immagine del worker corrispondente non è presente sull'host configurato, il sistema tenterà automaticamente di eseguirne il build partendo dai Dockerfile presenti nella cartella `docker/workers/`.

## Installazione Rapida con Docker Compose
Il modo più semplice per avviare l'intero stack (Frontend, Backend, Database) è utilizzare Docker Compose:

```bash
docker-compose up -d --build
```

L'applicazione sarà accessibile ai seguenti indirizzi:
- **Frontend**: `http://localhost` (Porta 80)
- **Backend (API)**: `http://localhost:8000`
- **Database**: `localhost:5432`

All'avvio, il database verrà inizializzato automaticamente con:
- Utente Admin: `admin` / Password: `admin`
- Database: `uptime_db` con estensione TimescaleDB abilitata.

## Configurazione Docker Host (Connessione ai Worker)
Il backend deve poter comunicare con un demone Docker per avviare i worker. Esistono due scenari principali:

### 1. Docker Locale (Linux/Unix)
Se stai eseguendo Docker su Linux, il backend è già configurato nel `docker-compose.yml` per montare il socket locale:
```yaml
volumes:
  - /var/run/docker.sock:/var/run/docker.sock
```
In questo caso, nell'area Admin -> Configurazione Docker, usa:
- **Tipo Connessione**: `unix://`
- **Percorso**: `/var/run/docker.sock`

### 2. Docker Host Remoto (TCP)
Se il server Docker è su una macchina diversa o se stai usando Windows senza mappatura del socket, devi esporre l'API di Docker via TCP (es. porta 2375).
Nell'area Admin -> Configurazione Docker del frontend:
- **Tipo Connessione**: `tcp://`
- **Host**: `192.168.x.x` (IP del server Docker)
- **Porta**: `2375`

**Nota Importante**: Se il backend gira dentro un container (come con Docker Compose), l'indirizzo `127.0.0.1` si riferisce al container stesso. Assicurati di usare l'IP reale della macchina host o il nome del servizio se configurato in una rete comune.

## Protocolli Supportati
Ogni protocollo ha un proprio worker dedicato in `docker/workers/`:
- **HTTP**: `http_worker.py` (Porta default: 80)
- **FTP**: `ftp_worker.py` (Porta default: 21)
- **SSH**: `ssh_worker.py` (Porta default: 22)
- **Ping**: `ping_worker.py` (Controllo TCP porta default: 80)
- **LDAP**: `ldap_worker.py` (Porta default: 389)
- **MySQL**: `mysql_worker.py` (Porta default: 3306)
- **PostgreSQL**: `postgresql_worker.py` (Porta default: 5432)

Per buildare le immagini dei worker (opzionale, il backend lo fa automaticamente):
```bash
cd docker/workers
docker build -t uptime-worker-http -f Dockerfile.http .
docker build -t uptime-worker-https -f Dockerfile.https .
docker build -t uptime-worker-ftp -f Dockerfile.ftp .
docker build -t uptime-worker-ssh -f Dockerfile.ssh .
docker build -t uptime-worker-ping -f Dockerfile.ping .
docker build -t uptime-worker-ldap -f Dockerfile.ldap .
docker build -t uptime-worker-mysql -f Dockerfile.mysql .
docker build -t uptime-worker-postgresql -f Dockerfile.postgresql .
```

## Note sui Log dei Worker
I worker sono configurati per operare in modalità **unbuffered**. Se riscontri problemi di visualizzazione dei log nei container, assicurati che la variabile d'ambiente `PYTHONUNBUFFERED=1` sia impostata (default nei Dockerfile forniti).

## Database
Il database è PostgreSQL con estensione **TimescaleDB** per la gestione efficiente dei dati temporali (hypertables).
È possibile inizializzarlo utilizzando lo script SQL fornito:
- **Script**: `backend/db/init.sql`

Lo script abilita l'estensione TimescaleDB, crea l'utente `uptime_user`, le tabelle necessarie (trasformando `service_checks` in una hypertable) e inserisce un utente admin di default (`admin`/`admin`).

Per eseguire l'inizializzazione manuale:
```bash
psql -U postgres -f backend/db/init.sql
```

## Sviluppo

### Configurazione PyCharm
Per un'esperienza di sviluppo ottimale in PyCharm, segui questi passaggi:
1. **Interprete Python**:
   - Assicurati di aver eseguito `uv sync` nella root del progetto.
   - In PyCharm, vai in `Settings` > `Project` > `Python Interpreter`.
   - Seleziona `.venv/Scripts/python.exe` (Windows) come interprete.
2. **Configurazione di Esecuzione (Run/Debug)**:
   - È stata inclusa una configurazione automatica in `.idea/runConfigurations/Backend.xml`.
   - Se non appare automaticamente, crea una nuova configurazione di tipo **FastAPI**.
   - **Application File**: `backend/app/main.py`.
   - **Working Directory**: La root del progetto (`uptimeMonitor`).
   - **Environment Variables**: Assicurati che `PYTHONPATH` includa la root del progetto se riscontri problemi di importazione.

### Backend
Il backend espone API REST su `http://localhost:8000`.
Per avviarlo da terminale:
```bash
# Installazione uv se non presente: curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync
uv run uvicorn backend.app.main:app --reload
```
Se riscontri errori di importazione, assicurati di aver configurato correttamente il `PYTHONPATH` o usa gli import assoluti come implementato.

### Frontend
Il frontend è accessibile su `http://localhost:4200`.
Per avviarlo localmente:
```bash
cd frontend
npm install
ng serve
```

## Struttura Frontend
Il frontend è sviluppato in Angular ed è così organizzato:
- **Dashboard**: Visualizzazione pubblica dell'uptime con grafici storici.
- **Admin**: Area riservata per la gestione di servizi, utenti e configurazione Docker.
- **Servizi API**: Integrazione con il backend FastAPI tramite `HttpClient`.
- **Grafici**: Utilizzo di `Chart.js` e `ng2-charts` per la visualizzazione dell'uptime.
