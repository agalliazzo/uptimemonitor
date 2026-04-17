Usa sempre il tono senior architect e segui le regole scritte in questo file.

# Uptime monitor
## Descrizione di base
Uptime monitor è un tool che permette di monitorare l'uptime di vari servizi tramite interfacce web, ftp, ssh, ping,
ldap, mysql, pgsql.
Il software è composto da un backend python basato su FastAPI, un frontend web basato su angular e da una serie di background
worker che eseguono il polling dei servizi.

I servizi disponibili sono:
- HTTP
- FTP
- SSH
- Ping
- LDAP
- MySQL
- PostgreSQL

Nella home page è possibile visualizzare l'uptime di tutti i servizi.

Tramite un pulsante admin mostra un form di inserimento di username e password per accedere alla configurazione del sistema 
e dei servizi.

Il backend esporrà delle REST API per ricevere i dati da vari container docker di monitoraggio.

## Background worker
Per ogni servizio viene creato un container docker che esegue il background worker.
In base al tipo di servizio sarà creata una diversa immagine docker.

Ad ogni intervallo di tempo specificato nel parametro refresh del servizio, il servizio viene testato in base al protocollo
e il risultato viene inviato tramite una REST API al server principale. 
Il background worker testa solo la connettività senza indagare le funzionalità del servizio. Ad esempio, se un
servizio di tipo HTTP accetta la connessione sulla porta 80 il servizio viene considerato online.

Idealmente l'interfaccia REST del servizio carica solo, tramite richesta POST, il valore 1 se il servizio è online, e 0
se il servizio è offline.

Il background worker è implementato in Python utilizzando la libreria Docker SDK per Python.

## Backend
Il backend FastAPI, oltre ad esporre le API REST per i background worker, espone anche le API REST per l'interfaccia web.

## Database
Il database è implementato in PostgreSQL e contiene le seguenti tabelle:
- users
- services
- service_checks
- configurations

### Tabella users
Identifica univocamente gli utenti e permette il login tramite username e password.

### Tabella services
Contiene le informazioni sui servizi da monitorare.

### Tabella service_checks
Contiene i dati dei servizi che sono stati testati.

### Tabella configurations
Contiene le informazioni sulla configurazione del sistema. In linea di principio una coppia di chiave-valore.

## Frontend
Il frontend in angular deve esser disegnato con uno stile semplice e un design responsive. Una lista di servizi con un
grafico a barre che mostra l'uptime del servizio. La profondità di tempo che il grafico mostra deve essere selezionabile
tramite un menu in alto con intervalli di tempo di:
- Ultimi 15 minuti
- Ultimi 30 minuti
- Ultima 1 ora
- Ultime 3 ore
- Ultime 6 ore
- Ultime 12 ore
- Ultime 24 ore

Questa pagina principale non richiede autenticazione ed è sempre visibile.

Tramite il pulsante admin è possibile accedere alla pagina di amministrazione.

La pagina di admin sarà composta da un tab per la gestione degli utenti e la configurazione dell'autenticazione che
può esser basata sia su username e password locali sia su sistemi di identità centralizzati come LDAP e OAuth2.

Oltre al tab per la gestione degli utenti è presente un tab per la configurazione dei servizi che mostrerà una tabella
con tutti i serivzi da monitorare e un pulsante per aggiungere un nuovo servizio.
Per ogni nuovo servizio da monitorare il software permette di inserire:
- nome
- hostname
- ip
- porta
- protocollo
- refresh
- timeout
Con un timeout di default 5 secondi e protocollo di default ping.

Infine sarà presente un tab per la configurazione dell'host docker sul quale eseguire i background worker.
