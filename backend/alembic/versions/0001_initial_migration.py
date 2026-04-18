"""Initial migration

Revision ID: 0001
Revises: 
Create Date: 2026-04-18 15:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Questa migrazione riflette lo stato iniziale definito in init.sql
    # Se le tabelle esistono già, Alembic le tratterà come gestite.
    
    # 1. Tipi ENUM
    # Nota: su PostgreSQL gli ENUM devono essere creati prima delle tabelle
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'serviceprotocol') THEN CREATE TYPE serviceprotocol AS ENUM ('HTTP', 'HTTPS', 'FTP', 'SSH', 'PING', 'LDAP', 'MYSQL', 'POSTGRESQL'); END IF; END $$;")
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'servicevisibility') THEN CREATE TYPE servicevisibility AS ENUM ('PUBLIC', 'PRIVATE', 'TEAM'); END IF; END $$;")

    # 2. Tabella Teams
    op.create_table('teams',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_index(op.f('ix_teams_id'), 'teams', ['id'], unique=False)
    op.create_index(op.f('ix_teams_name'), 'teams', ['name'], unique=False)

    # 3. Tabella Users
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Integer(), server_default='1', nullable=True),
        sa.Column('team_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['team_id'], ['teams.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_team_id'), 'users', ['team_id'], unique=False)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=False)

    # 4. Tabella Services
    op.create_table('services',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('hostname', sa.String(length=255), nullable=False),
        sa.Column('ip', sa.String(length=255), nullable=True),
        sa.Column('port', sa.Integer(), nullable=False),
        sa.Column('protocol', postgresql.ENUM('HTTP', 'HTTPS', 'FTP', 'SSH', 'PING', 'LDAP', 'MYSQL', 'POSTGRESQL', name='serviceprotocol', create_type=False), server_default='PING', nullable=True),
        sa.Column('refresh', sa.Integer(), server_default='60', nullable=True),
        sa.Column('timeout', sa.Integer(), server_default='5', nullable=True),
        sa.Column('owner_id', sa.Integer(), nullable=True),
        sa.Column('visibility', postgresql.ENUM('PUBLIC', 'PRIVATE', 'TEAM', name='servicevisibility', create_type=False), server_default='PUBLIC', nullable=True),
        sa.ForeignKeyConstraint(['owner_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_services_id'), 'services', ['id'], unique=False)
    op.create_index(op.f('ix_services_owner_id'), 'services', ['owner_id'], unique=False)

    # 5. Tabella Service Checks
    op.create_table('service_checks',
        sa.Column('service_id', sa.Integer(), nullable=True),
        sa.Column('status', sa.Integer(), nullable=True),
        sa.Column('latency', sa.Float(), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.ForeignKeyConstraint(['service_id'], ['services.id'], ondelete='CASCADE'),
    )
    op.create_index(op.f('ix_service_checks_service_id'), 'service_checks', ['service_id'], unique=False)
    op.create_index(op.f('ix_service_checks_timestamp'), 'service_checks', ['timestamp'], unique=False)

    # Nota: TimescaleDB hypertable deve essere creata via SQL raw perché Alembic/SQLAlchemy non la supportano nativamente
    op.execute("DO $$ BEGIN PERFORM create_hypertable('service_checks', 'timestamp', if_not_exists => TRUE); EXCEPTION WHEN OTHERS THEN RAISE NOTICE 'Could not create hypertable: %', SQLERRM; END $$;")

    # 6. Tabella Configurations
    op.create_table('configurations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('key', sa.String(length=255), nullable=False),
        sa.Column('value', sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('key')
    )
    op.create_index(op.f('ix_configurations_id'), 'configurations', ['id'], unique=False)
    op.create_index(op.f('ix_configurations_key'), 'configurations', ['key'], unique=False)

    # 7. Dati iniziali
    # Password 'admin' (generata con bcrypt rounds=12)
    op.execute("INSERT INTO users (username, hashed_password, is_active) VALUES ('admin', '$2b$12$Ht/envGAIqYYAa.pNz45x.zaWL/tZ8mOGfN/a2CVaV9IvyGQwND1S', 1) ON CONFLICT (username) DO NOTHING;")
    op.execute("INSERT INTO configurations (key, value) VALUES ('docker_conn_type', 'unix://'), ('docker_host', '/var/run/docker.sock'), ('docker_port', '') ON CONFLICT (key) DO NOTHING;")


def downgrade() -> None:
    op.drop_table('configurations')
    op.drop_table('service_checks')
    op.drop_table('services')
    op.drop_table('users')
    op.drop_table('teams')
    op.execute("DROP TYPE IF EXISTS servicevisibility")
    op.execute("DROP TYPE IF EXISTS serviceprotocol")
