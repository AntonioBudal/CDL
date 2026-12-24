"""Coletor da biblioteca (spec 131): itens, execuções, configuração e mapa de assuntos.

Revision ID: 0002_coletor
Revises: 0001_catalogo
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0002_coletor'
down_revision: Union[str, Sequence[str], None] = '0001_catalogo'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

STAGES = ('candidata', 'baixada', 'limpa', 'convertida', 'classificada', 'publicada', 'conferencia', 'recusada', 'falhou')


def upgrade() -> None:
    op.create_table(
        'coleta_item',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('source', sa.String(length=40), nullable=False),
        sa.Column('code', sa.String(length=120), nullable=False),
        sa.Column('stage', sa.String(length=16), server_default=sa.text("'candidata'"), nullable=False),
        sa.Column('reason', sa.Text(), server_default=sa.text("''"), nullable=False),
        sa.Column('alerts', sa.Text(), server_default=sa.text("'[]'"), nullable=False),
        sa.Column('attempts', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('next_attempt_at', sa.DateTime(), nullable=True),
        sa.Column('title', sa.Text(), nullable=False),
        sa.Column('language', sa.String(length=12), nullable=False),
        sa.Column('record', sa.Text(), nullable=False),
        sa.Column('work_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('finished_at', sa.DateTime(), nullable=True),
        sa.CheckConstraint("stage IN (" + ", ".join(repr(s) for s in STAGES) + ")", name='ck_coleta_item_stage_valid'),
        sa.ForeignKeyConstraint(['work_id'], ['works.id'], name='fk_coleta_item_work_id_works', ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name='pk_coleta_item'),
    )
    op.create_index('uq_coleta_item_source_code', 'coleta_item', ['source', 'code'], unique=True)
    op.create_index('ix_coleta_item_stage_finished', 'coleta_item', ['stage', 'finished_at'])
    op.create_index('ix_coleta_item_work_id', 'coleta_item', ['work_id'])
    op.create_table(
        'coleta_execucao',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('kind', sa.String(length=16), nullable=False),
        sa.Column('started_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('finished_at', sa.DateTime(), nullable=True),
        sa.Column('outcome', sa.Text(), server_default=sa.text("''"), nullable=False),
        sa.Column('report', sa.Text(), server_default=sa.text("'{}'"), nullable=False),
        sa.PrimaryKeyConstraint('id', name='pk_coleta_execucao'),
    )
    op.create_index('ix_coleta_execucao_started_at', 'coleta_execucao', ['started_at'])
    op.create_table(
        'coleta_config',
        sa.Column('key', sa.String(length=40), nullable=False),
        sa.Column('value', sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint('key', name='pk_coleta_config'),
    )
    op.create_table(
        'mapa_assunto',
        sa.Column('scheme', sa.String(length=16), nullable=False),
        sa.Column('value', sa.Text(), nullable=False),
        sa.Column('term_ids', sa.Text(), server_default=sa.text("'[]'"), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.PrimaryKeyConstraint('scheme', 'value', name='pk_mapa_assunto'),
    )


def downgrade() -> None:
    for table in ('mapa_assunto', 'coleta_config', 'coleta_execucao', 'coleta_item'):
        op.drop_table(table)
