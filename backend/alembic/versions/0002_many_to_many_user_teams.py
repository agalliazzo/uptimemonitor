"""many_to_many_user_teams

Revision ID: 0002
Revises: 0001
Create Date: 2026-04-18 17:45:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Crea la tabella di associazione user_teams
    op.create_table('user_teams',
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('team_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['team_id'], ['teams.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('user_id', 'team_id')
    )

    # 2. Migra i dati esistenti da users.team_id a user_teams
    op.execute("INSERT INTO user_teams (user_id, team_id) SELECT id, team_id FROM users WHERE team_id IS NOT NULL")

    # 3. Aggiungi team_id alla tabella services
    op.add_column('services', sa.Column('team_id', sa.Integer(), nullable=True))
    op.create_foreign_key('fk_services_team_id_teams', 'services', 'teams', ['team_id'], ['id'])

    # 4. Rimuovi team_id dalla tabella users
    # Usiamo un blocco SQL per rimuovere il vincolo se esiste, dato che il nome potrebbe variare o non essere esplicitamente definito
    # In 0001 non è stato dato un nome esplicito, quindi Postgres lo ha generato (probabilmente users_team_id_fkey)
    op.execute("""
        DO $$ 
        DECLARE 
            constraint_name TEXT;
        BEGIN 
            SELECT conname INTO constraint_name
            FROM pg_constraint con
            JOIN pg_class rel ON rel.oid = con.conrelid
            JOIN pg_namespace nsp ON nsp.oid = rel.relnamespace
            WHERE nsp.nspname = 'public' 
              AND rel.relname = 'users' 
              AND con.contype = 'f'
              AND EXISTS (
                  SELECT 1 FROM pg_attribute a 
                  WHERE a.attrelid = rel.oid 
                    AND a.attnum = ANY(con.conkey) 
                    AND a.attname = 'team_id'
              );
            
            IF constraint_name IS NOT NULL THEN
                EXECUTE 'ALTER TABLE users DROP CONSTRAINT ' || quote_ident(constraint_name);
            END IF;
        END $$;
    """)
    op.drop_column('users', 'team_id')


def downgrade() -> None:
    # 1. Aggiungi nuovamente team_id alla tabella users
    op.add_column('users', sa.Column('team_id', sa.Integer(), nullable=True))
    op.create_foreign_key('fk_users_team_id_teams', 'users', 'teams', ['team_id'], ['id'], ondelete='SET NULL')

    # 2. Ripristina i dati (prendendo il primo team se ce ne sono multipli)
    op.execute("UPDATE users SET team_id = (SELECT team_id FROM user_teams WHERE user_id = users.id LIMIT 1)")

    # 3. Rimuovi team_id dalla tabella services
    op.drop_constraint('fk_services_team_id_teams', 'services', type_='foreignkey')
    op.drop_column('services', 'team_id')

    # 4. Rimuovi la tabella user_teams
    op.drop_table('user_teams')
