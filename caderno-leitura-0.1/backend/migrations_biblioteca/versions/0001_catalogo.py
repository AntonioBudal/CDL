"""Catálogo da biblioteca pública (spec 130): tabelas e índice de busca FTS5 do ``catalogo.db``.

Revision ID: 0001_catalogo
Revises:
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0001_catalogo'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('people',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.Text(), nullable=False),
    sa.Column('normalized_name', sa.Text(), nullable=False),
    sa.Column('aliases', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('birth_year', sa.Integer(), nullable=True),
    sa.Column('death_year', sa.Integer(), nullable=True),
    sa.Column('is_anonymous', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.CheckConstraint('length(trim(name)) > 0', name=op.f('ck_people_name_not_blank')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_people'))
    )
    with op.batch_alter_table('people', schema=None) as batch_op:
        batch_op.create_index('ix_people_normalized_name', ['normalized_name'], unique=False)

    op.create_table('terms',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('kind', sa.String(length=12), nullable=False),
    sa.Column('slug', sa.String(length=120), nullable=False),
    sa.Column('seed_key', sa.String(length=140), nullable=True),
    sa.Column('parent_id', sa.Integer(), nullable=True),
    sa.Column('is_active', sa.Boolean(), server_default=sa.text('1'), nullable=False),
    sa.Column('merged_into_id', sa.Integer(), nullable=True),
    sa.Column('position', sa.Integer(), server_default=sa.text('0'), nullable=False),
    sa.Column('shortcut', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.CheckConstraint("kind IN ('categoria', 'tema', 'epoca', 'lugar', 'genero', 'atalho')", name=op.f('ck_terms_kind_valid')),
    sa.ForeignKeyConstraint(['merged_into_id'], ['terms.id'], name=op.f('fk_terms_merged_into_id_terms'), ondelete='SET NULL'),
    sa.ForeignKeyConstraint(['parent_id'], ['terms.id'], name=op.f('fk_terms_parent_id_terms'), ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_terms')),
    sa.UniqueConstraint('seed_key', name=op.f('uq_terms_seed_key'))
    )
    with op.batch_alter_table('terms', schema=None) as batch_op:
        batch_op.create_index('ix_terms_parent_id', ['parent_id'], unique=False)
        batch_op.create_index('uq_terms_kind_slug', ['kind', 'slug'], unique=True)

    op.create_table('works',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('title', sa.Text(), nullable=False),
    sa.Column('subtitle', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('original_title', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('slug', sa.String(length=120), nullable=False),
    sa.Column('language', sa.String(length=12), nullable=False),
    sa.Column('year', sa.Integer(), nullable=True),
    sa.Column('description', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('group_key', sa.String(length=160), nullable=True),
    sa.Column('status', sa.String(length=16), server_default=sa.text("'rascunho'"), nullable=False),
    sa.Column('status_reason', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('rights_basis', sa.String(length=24), server_default=sa.text("('')"), nullable=False),
    sa.Column('license_code', sa.String(length=24), server_default=sa.text("('')"), nullable=False),
    sa.Column('license_url', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('rights_note', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('rights_reviewed_by', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('rights_reviewed_at', sa.DateTime(), nullable=True),
    sa.Column('source', sa.String(length=40), server_default=sa.text("'manual'"), nullable=False),
    sa.Column('source_id', sa.String(length=120), nullable=True),
    sa.Column('source_name', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('source_url', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('downloads', sa.Integer(), server_default=sa.text('0'), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    sa.Column('published_at', sa.DateTime(), nullable=True),
    sa.CheckConstraint("status IN ('rascunho', 'conferencia', 'publicada', 'retirada')", name=op.f('ck_works_status_valid')),
    sa.CheckConstraint('length(trim(title)) > 0', name=op.f('ck_works_title_not_blank')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_works'))
    )
    with op.batch_alter_table('works', schema=None) as batch_op:
        batch_op.create_index('ix_works_group_key', ['group_key'], unique=False)
        batch_op.create_index('ix_works_status_language', ['status', 'language'], unique=False)
        batch_op.create_index('ix_works_status_published', ['status', 'published_at'], unique=False)
        batch_op.create_index('uq_works_source', ['source', 'source_id'], unique=True, sqlite_where=sa.text('source_id IS NOT NULL'))

    op.create_table('files',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('work_id', sa.Integer(), nullable=False),
    sa.Column('format', sa.String(length=8), nullable=False),
    sa.Column('sha256', sa.String(length=64), nullable=False),
    sa.Column('size', sa.Integer(), nullable=False),
    sa.Column('pages', sa.Integer(), nullable=True),
    sa.Column('is_generated', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('warnings', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    sa.CheckConstraint('size > 0', name=op.f('ck_files_size_positive')),
    sa.ForeignKeyConstraint(['work_id'], ['works.id'], name=op.f('fk_files_work_id_works'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_files'))
    )
    with op.batch_alter_table('files', schema=None) as batch_op:
        batch_op.create_index('ix_files_work_id', ['work_id'], unique=False)
        batch_op.create_index('uq_files_sha256', ['sha256'], unique=True)

    op.create_table('removal_requests',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('work_id', sa.Integer(), nullable=False),
    sa.Column('reason', sa.String(length=24), nullable=False),
    sa.Column('message', sa.Text(), nullable=False),
    sa.Column('contact', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    sa.Column('closed_at', sa.DateTime(), nullable=True),
    sa.Column('outcome', sa.String(length=16), server_default=sa.text("('')"), nullable=False),
    sa.Column('outcome_note', sa.Text(), server_default=sa.text("('')"), nullable=False),
    sa.ForeignKeyConstraint(['work_id'], ['works.id'], name=op.f('fk_removal_requests_work_id_works'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_removal_requests'))
    )
    with op.batch_alter_table('removal_requests', schema=None) as batch_op:
        batch_op.create_index('ix_removal_requests_closed_at', ['closed_at'], unique=False)
        batch_op.create_index(batch_op.f('ix_removal_requests_work_id'), ['work_id'], unique=False)

    op.create_table('term_labels',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('term_id', sa.Integer(), nullable=False),
    sa.Column('lang', sa.String(length=12), nullable=False),
    sa.Column('label', sa.Text(), nullable=False),
    sa.Column('normalized', sa.Text(), nullable=False),
    sa.Column('is_preferred', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.CheckConstraint('length(trim(label)) > 0', name=op.f('ck_term_labels_label_not_blank')),
    sa.ForeignKeyConstraint(['term_id'], ['terms.id'], name=op.f('fk_term_labels_term_id_terms'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_term_labels'))
    )
    with op.batch_alter_table('term_labels', schema=None) as batch_op:
        batch_op.create_index('ix_term_labels_normalized', ['normalized'], unique=False)
        batch_op.create_index('uq_term_labels_term_lang_normalized', ['term_id', 'lang', 'normalized'], unique=True)

    op.create_table('term_relations',
    sa.Column('term_id', sa.Integer(), nullable=False),
    sa.Column('related_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['related_id'], ['terms.id'], name=op.f('fk_term_relations_related_id_terms'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['term_id'], ['terms.id'], name=op.f('fk_term_relations_term_id_terms'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('term_id', 'related_id', name=op.f('pk_term_relations'))
    )
    op.create_table('work_people',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('work_id', sa.Integer(), nullable=False),
    sa.Column('person_id', sa.Integer(), nullable=False),
    sa.Column('role', sa.String(length=16), nullable=False),
    sa.Column('position', sa.Integer(), server_default=sa.text('0'), nullable=False),
    sa.CheckConstraint("role IN ('autor', 'tradutor', 'organizador', 'ilustrador', 'prefaciador')", name=op.f('ck_work_people_role_valid')),
    sa.ForeignKeyConstraint(['person_id'], ['people.id'], name=op.f('fk_work_people_person_id_people'), ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['work_id'], ['works.id'], name=op.f('fk_work_people_work_id_works'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_work_people'))
    )
    with op.batch_alter_table('work_people', schema=None) as batch_op:
        batch_op.create_index('ix_work_people_person_role', ['person_id', 'role'], unique=False)
        batch_op.create_index('uq_work_people_work_person_role', ['work_id', 'person_id', 'role'], unique=True)

    op.create_table('work_subjects',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('work_id', sa.Integer(), nullable=False),
    sa.Column('scheme', sa.String(length=16), nullable=False),
    sa.Column('value', sa.Text(), nullable=False),
    sa.ForeignKeyConstraint(['work_id'], ['works.id'], name=op.f('fk_work_subjects_work_id_works'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_work_subjects'))
    )
    with op.batch_alter_table('work_subjects', schema=None) as batch_op:
        batch_op.create_index('ix_work_subjects_scheme_value', ['scheme', 'value'], unique=False)
        batch_op.create_index(batch_op.f('ix_work_subjects_work_id'), ['work_id'], unique=False)

    op.create_table('work_terms',
    sa.Column('term_id', sa.Integer(), nullable=False),
    sa.Column('work_id', sa.Integer(), nullable=False),
    sa.Column('kind', sa.String(length=12), nullable=False),
    sa.Column('is_direct', sa.Boolean(), server_default=sa.text('1'), nullable=False),
    sa.Column('origin', sa.String(length=8), server_default=sa.text("'manual'"), nullable=False),
    sa.ForeignKeyConstraint(['term_id'], ['terms.id'], name=op.f('fk_work_terms_term_id_terms'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['work_id'], ['works.id'], name=op.f('fk_work_terms_work_id_works'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('term_id', 'work_id', name=op.f('pk_work_terms'))
    )
    with op.batch_alter_table('work_terms', schema=None) as batch_op:
        batch_op.create_index('ix_work_terms_kind_work_term', ['kind', 'work_id', 'term_id'], unique=False)

    # Texto já normalizado pelo serviço (sem acento); as colunas seguem os pesos usados em search.py.
    op.execute(
        "CREATE VIRTUAL TABLE work_search USING fts5("
        "title, people, terms, extra, tokenize = \"unicode61 remove_diacritics 2\", prefix = '2 3 4')"
    )


def downgrade() -> None:
    op.execute("DROP TABLE work_search")
    with op.batch_alter_table('work_terms', schema=None) as batch_op:
        batch_op.drop_index('ix_work_terms_kind_work_term')

    op.drop_table('work_terms')
    with op.batch_alter_table('work_subjects', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_work_subjects_work_id'))
        batch_op.drop_index('ix_work_subjects_scheme_value')

    op.drop_table('work_subjects')
    with op.batch_alter_table('work_people', schema=None) as batch_op:
        batch_op.drop_index('uq_work_people_work_person_role')
        batch_op.drop_index('ix_work_people_person_role')

    op.drop_table('work_people')
    op.drop_table('term_relations')
    with op.batch_alter_table('term_labels', schema=None) as batch_op:
        batch_op.drop_index('uq_term_labels_term_lang_normalized')
        batch_op.drop_index('ix_term_labels_normalized')

    op.drop_table('term_labels')
    with op.batch_alter_table('removal_requests', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_removal_requests_work_id'))
        batch_op.drop_index('ix_removal_requests_closed_at')

    op.drop_table('removal_requests')
    with op.batch_alter_table('files', schema=None) as batch_op:
        batch_op.drop_index('uq_files_sha256')
        batch_op.drop_index('ix_files_work_id')

    op.drop_table('files')
    with op.batch_alter_table('works', schema=None) as batch_op:
        batch_op.drop_index('uq_works_source', sqlite_where=sa.text('source_id IS NOT NULL'))
        batch_op.drop_index('ix_works_status_published')
        batch_op.drop_index('ix_works_status_language')
        batch_op.drop_index('ix_works_group_key')

    op.drop_table('works')
    with op.batch_alter_table('terms', schema=None) as batch_op:
        batch_op.drop_index('uq_terms_kind_slug')
        batch_op.drop_index('ix_terms_parent_id')

    op.drop_table('terms')
    with op.batch_alter_table('people', schema=None) as batch_op:
        batch_op.drop_index('ix_people_normalized_name')

    op.drop_table('people')
