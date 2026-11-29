"""inc4 bản campus: campus_snapshot, campus_request; campus_template gets its bản đang dùng, revision and stamps

Revision ID: a0400a1b2c3d
Revises: e0150a1b2c3d
Create Date: 2026-11-20 10:00:00

INC-4 (brief INC-04, design 02 §3, physical_overrides.yaml):
- campus_snapshot: bản đang dùng of a template at a campus (content JSONB, never changed);
- campus_request: one row per Send for Approval (Data_Dictionary Campus Request + proposal, note, status_before,
  reviewed_at, người / thời gian tạo - cập nhật);
- campus_template: current_snapshot_id, revision (DR-05), created / updated (CR-015). Rows already there get the
  seed values, like the other stamped tables in e0150a1b2c3d.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = 'a0400a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'e0150a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SEED_BY, SEED_AT = 'EMP-011', '2025-12-15 08:00:00+07'
TS = sa.DateTime(timezone=True)


def upgrade() -> None:
    op.create_table(
        'campus_snapshot',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('template_code', sa.String(10), sa.ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False),
        sa.Column('org_code', sa.String(12), sa.ForeignKey('org_unit.org_code'), nullable=False),
        sa.Column('base_version', sa.Integer(), nullable=False),
        sa.Column('content', postgresql.JSONB(), nullable=False),
        sa.Column('reason', sa.Text(), nullable=False),
        sa.Column('created_by', sa.String(10), nullable=False),
        sa.Column('created_at', TS, nullable=False),
    )
    op.create_table(
        'campus_request',
        sa.Column('req_code', sa.String(10), primary_key=True),
        sa.Column('template_code', sa.String(10), sa.ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False),
        sa.Column('org_code', sa.String(12), sa.ForeignKey('org_unit.org_code'), nullable=False),
        sa.Column('base_version', sa.Integer(), nullable=False),
        sa.Column('change_lines', postgresql.JSONB(), nullable=False),
        sa.Column('proposal', postgresql.JSONB(), nullable=False),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('requested_by', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=False),
        sa.Column('requested_at', TS, nullable=False),
        sa.Column('status_before', sa.String(20), nullable=False),
        sa.Column('result', sa.String(20), nullable=True),
        sa.Column('reviewed_by', sa.String(10), nullable=True),
        sa.Column('reviewed_at', TS, nullable=True),
        sa.Column('review_comment', sa.Text(), nullable=True),
        sa.Column('created_by', sa.String(10), nullable=False),
        sa.Column('created_at', TS, nullable=False),
        sa.Column('updated_by', sa.String(10), nullable=False),
        sa.Column('updated_at', TS, nullable=False),
    )
    op.add_column('campus_template', sa.Column('current_snapshot_id', sa.Integer(), nullable=True))
    op.create_foreign_key('fk_campus_template_snapshot', 'campus_template', 'campus_snapshot', ['current_snapshot_id'], ['id'])
    op.add_column('campus_template', sa.Column('revision', sa.Integer(), nullable=False, server_default='1'))
    for col, kind, value in (('created_by', sa.String(10), f"'{SEED_BY}'"), ('created_at', TS, f"'{SEED_AT}'"),
                             ('updated_by', sa.String(10), f"'{SEED_BY}'"), ('updated_at', TS, f"'{SEED_AT}'")):
        op.add_column('campus_template', sa.Column(col, kind, nullable=True))
        op.execute(f'UPDATE campus_template SET {col} = {value} WHERE {col} IS NULL')
        op.alter_column('campus_template', col, existing_type=kind, nullable=False)


def downgrade() -> None:
    for col in ('updated_at', 'updated_by', 'created_at', 'created_by', 'revision'):
        op.drop_column('campus_template', col)
    op.drop_constraint('fk_campus_template_snapshot', 'campus_template', type_='foreignkey')
    op.drop_column('campus_template', 'current_snapshot_id')
    op.drop_table('campus_request')
    op.drop_table('campus_snapshot')
