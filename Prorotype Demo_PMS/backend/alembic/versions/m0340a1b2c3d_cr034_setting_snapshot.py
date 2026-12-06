"""cr034 normalization setting snapshot

Revision ID: m0340a1b2c3d
Revises: l0301a1b2c3d
Create Date: 2026-12-06 18:00:00

CR-034 (decision 0036 B4, C2; BR-27.3): bản lưu cài đặt chuẩn hóa of the cycle of one campus, written when it is published
(services/normalization/publish.py). A database that already holds published cycles (Published / Closed) gets a snapshot of
the settings in force now for each of them, the time and the person of its publish when the history has them (else the first
person who applied a level, else the system date): the same as the seed gives the cycles of 2025 (default settings).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = 'm0340a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'l0301a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

BACKFILL = """
INSERT INTO normalization_setting_snapshot (cycle_id, guideline, min_pool_size, saved_at, saved_by)
SELECT c.id,
       (SELECT jsonb_agg(jsonb_build_object('level_code', g.level_code, 'standard_share', g.standard_share::text,
                                            'tolerance', g.tolerance::text) ORDER BY g.level_code)
          FROM guideline_distribution g),
       COALESCE((SELECT s.min_pool_size FROM normalization_setting s WHERE s.id = 1), 5),
       COALESCE((SELECT max(a.biz_at) FROM audit_log a WHERE a.entity = 'Appraisal Cycle' AND a.event = 'publish_pool'
                   AND a.entity_key = c.cycle_code || ' ' || c.org_code),
                (SELECT max(gs.published_date)::timestamptz FROM goal_sheet gs WHERE gs.cycle_id = c.id),
                now()),
       COALESCE((SELECT a.actor_emp FROM audit_log a WHERE a.entity = 'Appraisal Cycle' AND a.event = 'publish_pool'
                   AND a.entity_key = c.cycle_code || ' ' || c.org_code AND a.actor_emp IS NOT NULL
                 ORDER BY a.id DESC LIMIT 1),
                (SELECT r.applied_by FROM normalization_record r WHERE r.cycle_id = c.id ORDER BY r.norm_id LIMIT 1))
  FROM appraisal_cycle c
 WHERE c.status IN ('Published', 'Closed')
   AND EXISTS (SELECT 1 FROM guideline_distribution)
   AND EXISTS (SELECT 1 FROM normalization_record r WHERE r.cycle_id = c.id)
"""


def upgrade() -> None:
    op.create_table(
        'normalization_setting_snapshot',
        sa.Column('cycle_id', sa.Integer(), sa.ForeignKey('appraisal_cycle.id'), primary_key=True),
        sa.Column('guideline', postgresql.JSONB(), nullable=False),
        sa.Column('min_pool_size', sa.Integer(), nullable=False),
        sa.Column('saved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('saved_by', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=False),
    )
    if op.get_bind().dialect.name == 'postgresql':
        op.execute(BACKFILL)


def downgrade() -> None:
    op.drop_table('normalization_setting_snapshot')
