-- Script di inizializzazione per PostgreSQL
-- Crea le estensioni e gestisce i permessi

-- Abilita l'estensione TimescaleDB
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

-- L'utente uptime_user viene solitamente creato da Docker (POSTGRES_USER)
-- o gestito esternamente. In questo ambiente assumiamo esista già.

-- Nota: Tutte le tabelle e i tipi sono gestiti da Alembic.
