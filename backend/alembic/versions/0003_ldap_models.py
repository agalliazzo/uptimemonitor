"""LDAP models

Revision ID: 0003_ldap_models
Revises: 0002_many_to_many_user_teams
Create Date: 2026-04-18 20:45:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0003_ldap_models'
down_revision = '0002_many_to_many_user_teams'
branch_labels = None
depends_on = None

def upgrade():
    # Create ldap_configs table
    op.create_table(
        'ldap_configs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('enabled', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('server_url', sa.String(), nullable=True),
        sa.Column('base_dn', sa.String(), nullable=True),
        sa.Column('bind_dn', sa.String(), nullable=True),
        sa.Column('bind_password', sa.String(), nullable=True),
        sa.Column('user_search_base', sa.String(), nullable=True),
        sa.Column('user_filter', sa.String(), nullable=True),
        sa.Column('group_search_base', sa.String(), nullable=True),
        sa.Column('group_filter', sa.String(), nullable=True),
        sa.Column('group_name_attribute', sa.String(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_ldap_configs_id'), 'ldap_configs', ['id'], unique=False)

    # Create ldap_group_mappings table
    op.create_table(
        'ldap_group_mappings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('ldap_group', sa.String(), nullable=False),
        sa.Column('team_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['team_id'], ['teams.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_ldap_group_mappings_id'), 'ldap_group_mappings', ['id'], unique=False)

def downgrade():
    op.drop_index(op.f('ix_ldap_group_mappings_id'), table_name='ldap_group_mappings')
    op.drop_table('ldap_group_mappings')
    op.drop_index(op.f('ix_ldap_configs_id'), table_name='ldap_configs')
    op.drop_table('ldap_configs')
