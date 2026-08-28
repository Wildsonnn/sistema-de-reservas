"""auth hardening, soft delete, updated_at, composite index

Revision ID: f46e512c9b15
Revises: bd1711178094
Create Date: 2026-08-28 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f46e512c9b15'
down_revision: Union[str, None] = 'bd1711178094'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    now = sa.text("CURRENT_TIMESTAMP")

    op.add_column('clientes', sa.Column('updated_at', sa.DateTime(timezone=True), server_default=now, nullable=False))
    op.add_column('clientes', sa.Column('ativo', sa.Boolean(), server_default=sa.true(), nullable=False))

    op.add_column('recursos', sa.Column('updated_at', sa.DateTime(timezone=True), server_default=now, nullable=False))
    op.add_column('recursos', sa.Column('ativo', sa.Boolean(), server_default=sa.true(), nullable=False))

    op.add_column('reservas', sa.Column('updated_at', sa.DateTime(timezone=True), server_default=now, nullable=False))
    op.create_index(
        'ix_reservas_recurso_data_horario',
        'reservas',
        ['recurso_id', 'data', 'hora_inicio', 'hora_fim'],
    )

    op.add_column('users', sa.Column('updated_at', sa.DateTime(timezone=True), server_default=now, nullable=False))

    op.create_table(
        'refresh_tokens',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('token_hash', sa.String(length=64), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('revoked', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_refresh_tokens_user_id'), 'refresh_tokens', ['user_id'])
    op.create_index(op.f('ix_refresh_tokens_token_hash'), 'refresh_tokens', ['token_hash'], unique=True)

    op.create_table(
        'password_reset_tokens',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('token_hash', sa.String(length=64), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('used', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_password_reset_tokens_user_id'), 'password_reset_tokens', ['user_id'])
    op.create_index(op.f('ix_password_reset_tokens_token_hash'), 'password_reset_tokens', ['token_hash'], unique=True)


def downgrade() -> None:
    op.drop_index(op.f('ix_password_reset_tokens_token_hash'), table_name='password_reset_tokens')
    op.drop_index(op.f('ix_password_reset_tokens_user_id'), table_name='password_reset_tokens')
    op.drop_table('password_reset_tokens')

    op.drop_index(op.f('ix_refresh_tokens_token_hash'), table_name='refresh_tokens')
    op.drop_index(op.f('ix_refresh_tokens_user_id'), table_name='refresh_tokens')
    op.drop_table('refresh_tokens')

    op.drop_column('users', 'updated_at')

    op.drop_index('ix_reservas_recurso_data_horario', table_name='reservas')
    op.drop_column('reservas', 'updated_at')

    op.drop_column('recursos', 'ativo')
    op.drop_column('recursos', 'updated_at')

    op.drop_column('clientes', 'ativo')
    op.drop_column('clientes', 'updated_at')
