"""inc5 goal sheet and goal line (menu 3, Employee Goal Setting)

Revision ID: f0500a1b2c3d
Revises: c0190a1b2c3d
Create Date: 2026-11-24 02:00:00

INC-5 (brief INC-05, design 02 §2, §3): one goal sheet per employee per cycle (GS-<year>-<number>, DR-44) and one goal
line per KPI copied from the bản đang dùng of the campus (BR-39.1). The Mid-Year, Year-End and normalization columns of
Data_Dictionary are created now and stay empty until INC-6 .. INC-8.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = 'f0500a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'c0190a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _stamps() -> list[sa.Column]:
    return [sa.Column('created_by', sa.String(10), nullable=False), sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
            sa.Column('updated_by', sa.String(10), nullable=False), sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)]


def upgrade() -> None:
    op.create_table(
        'goal_sheet',
        sa.Column('goal_sheet_id', sa.String(20), primary_key=True),
        sa.Column('cycle_id', sa.Integer, sa.ForeignKey('appraisal_cycle.id'), nullable=False),
        sa.Column('cycle_code', sa.String(12), nullable=False),
        sa.Column('emp_code', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=False),
        sa.Column('template_code', sa.String(10), sa.ForeignKey('template.template_code')),
        sa.Column('l1_emp_code', sa.String(10), sa.ForeignKey('employee.emp_code')),
        sa.Column('calibration_pool', sa.String(12), sa.ForeignKey('org_unit.org_code'), nullable=False),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('source_version', sa.String(30)),
        sa.Column('source_snapshot_id', sa.Integer, sa.ForeignKey('campus_snapshot.id')),
        sa.Column('previous_snapshot_id', sa.Integer, sa.ForeignKey('campus_snapshot.id')),
        sa.Column('exception_reason', sa.String(20)),
        sa.Column('goal_due', sa.Date),
        sa.Column('goal_submitted_at', sa.DateTime(timezone=True)),
        sa.Column('goal_submitted_by', sa.String(10)),
        sa.Column('reapplied_at', sa.Date),
        sa.Column('resubmit_due', sa.Date),
        sa.Column('revision', sa.Integer, nullable=False, server_default='1'),
        sa.Column('self_due_date', sa.Date),
        sa.Column('self_ext_reason', sa.Text),
        sa.Column('self_ext_by', sa.String(10)),
        sa.Column('self_missing', sa.String(1), nullable=False, server_default='N'),
        sa.Column('my_incomplete', sa.String(1), nullable=False, server_default='N'),
        sa.Column('l1_missing', sa.String(1), nullable=False, server_default='N'),
        sa.Column('my_l1_submitted_by', sa.String(10)),
        sa.Column('ye_l1_submitted_by', sa.String(10)),
        sa.Column('ye_self_score', sa.Numeric(12, 6)),
        sa.Column('ye_l1_score', sa.Numeric(12, 6)),
        sa.Column('pre_norm_score', sa.Numeric(12, 6)),
        sa.Column('pre_norm_level', sa.String(2)),
        sa.Column('norm_pct', sa.Numeric(6, 4)),
        sa.Column('final_score', sa.Numeric(12, 6)),
        sa.Column('final_level', sa.String(2)),
        sa.Column('published_date', sa.Date),
        *_stamps(),
        sa.UniqueConstraint('cycle_id', 'emp_code'),
    )
    op.create_table(
        'goal_line',
        sa.Column('goal_sheet_id', sa.String(20), sa.ForeignKey('goal_sheet.goal_sheet_id', ondelete='CASCADE'), primary_key=True),
        sa.Column('kpi_code', sa.String(10), sa.ForeignKey('kpi.kpi_code'), primary_key=True),
        sa.Column('kra_code', sa.String(10), sa.ForeignKey('kra.kra_code'), nullable=False),
        sa.Column('kra_name', sa.String(100), nullable=False),
        sa.Column('kpi_name', sa.String(100), nullable=False),
        sa.Column('kra_order', sa.Integer, nullable=False),
        sa.Column('kpi_order', sa.Integer, nullable=False),
        sa.Column('kra_weight', sa.Numeric(5, 2), nullable=False),
        sa.Column('weight_in_kra', sa.Numeric(5, 2), nullable=False),
        sa.Column('target', sa.Numeric(14, 4), nullable=False),
        sa.Column('unit', sa.String(20)),
        sa.Column('progress_type', sa.String(12), nullable=False),
        sa.Column('direction', sa.String(8), nullable=False),
        sa.Column('cumulative', sa.String(1), nullable=False, server_default='N'),
        sa.Column('auto_rating', sa.String(1), nullable=False),
        sa.Column('rubric', postgresql.JSONB, nullable=False),
        sa.Column('rubric_viewed_at', sa.DateTime(timezone=True)),
        sa.Column('my_self_achievement', sa.Numeric(14, 4)),
        sa.Column('my_l1_achievement', sa.Numeric(14, 4)),
        sa.Column('ye_self_achievement', sa.Numeric(14, 4)),
        sa.Column('ye_l1_achievement', sa.Numeric(14, 4)),
        sa.Column('my_self_ach_edited', sa.String(1), nullable=False, server_default='N'),
        sa.Column('my_l1_ach_edited', sa.String(1), nullable=False, server_default='N'),
        sa.Column('ye_self_ach_edited', sa.String(1), nullable=False, server_default='N'),
        sa.Column('ye_l1_ach_edited', sa.String(1), nullable=False, server_default='N'),
        sa.Column('my_self_level', sa.String(2)),
        sa.Column('my_l1_level', sa.String(2)),
        sa.Column('ye_self_level', sa.String(2)),
        sa.Column('ye_l1_level', sa.String(2)),
        sa.Column('ye_kpi_score', sa.Numeric(12, 6)),
    )


def downgrade() -> None:
    op.drop_table('goal_line')
    op.drop_table('goal_sheet')
