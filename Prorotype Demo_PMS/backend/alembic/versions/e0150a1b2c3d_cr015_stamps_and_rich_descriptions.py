"""cr015 người / thời gian tạo, cập nhật; Mô tả / Ghi chú có định dạng

Revision ID: e0150a1b2c3d
Revises: d0140a1b2c3d
Create Date: 2026-11-20 01:00:00

CR-015 (decision 0015 B3, B4), prototype columns listed in physical_overrides.yaml:
- created_by / created_at / updated_by / updated_at on kra, kpi, template, appraisal_cycle, user_account; created_at on
  appraisal_policy (first saved version); updated_at on notification_setting. Rows already there get the seed values
  (EMP-011, 15/12/2025 08:00), like a fresh seed.
- kra.description, appraisal_cycle.description, user_account.note (Text, optional); kpi / template / policy description
  become Text because they keep their format (the limit counts letters, app.core.rich_text).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'e0150a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'd0140a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

STAMPED = ['kra', 'kpi', 'template', 'appraisal_cycle', 'user_account']
SEED_BY, SEED_AT = 'EMP-011', '2025-12-15 08:00:00+07'
TS = sa.DateTime(timezone=True)


def _required(table: str, column: str, kind, value_sql: str) -> None:
    op.add_column(table, sa.Column(column, kind, nullable=True))
    op.execute(f'UPDATE {table} SET {column} = {value_sql} WHERE {column} IS NULL')
    op.alter_column(table, column, existing_type=kind, nullable=False)


def upgrade() -> None:
    for t in STAMPED:
        _required(t, 'created_by', sa.String(10), f"'{SEED_BY}'")
        _required(t, 'created_at', TS, f"'{SEED_AT}'")
        _required(t, 'updated_by', sa.String(10), f"'{SEED_BY}'")
        _required(t, 'updated_at', TS, f"'{SEED_AT}'")
    _required('appraisal_policy', 'created_at', TS,
              'COALESCE((SELECT MIN(v.biz_at) FROM appraisal_policy_version v WHERE v.policy_code = appraisal_policy.policy_code), updated_at)')
    _required('notification_setting', 'updated_at', TS, f"'{SEED_AT}'")
    op.add_column('kra', sa.Column('description', sa.Text(), nullable=True))
    op.add_column('appraisal_cycle', sa.Column('description', sa.Text(), nullable=True))
    op.add_column('user_account', sa.Column('note', sa.Text(), nullable=True))
    op.alter_column('kpi', 'description', existing_type=sa.String(500), type_=sa.Text(), existing_nullable=False)
    op.alter_column('template', 'description', existing_type=sa.String(1500), type_=sa.Text(), existing_nullable=True)
    op.alter_column('appraisal_policy', 'description', existing_type=sa.String(500), type_=sa.Text(), existing_nullable=True)


def downgrade() -> None:
    op.alter_column('appraisal_policy', 'description', existing_type=sa.Text(), type_=sa.String(500), existing_nullable=True)
    op.alter_column('template', 'description', existing_type=sa.Text(), type_=sa.String(1500), existing_nullable=True)
    op.alter_column('kpi', 'description', existing_type=sa.Text(), type_=sa.String(500), existing_nullable=False)
    op.drop_column('user_account', 'note')
    op.drop_column('appraisal_cycle', 'description')
    op.drop_column('kra', 'description')
    op.drop_column('notification_setting', 'updated_at')
    op.drop_column('appraisal_policy', 'created_at')
    for t in STAMPED:
        for c in ('updated_at', 'updated_by', 'created_at', 'created_by'):
            op.drop_column(t, c)
