"""inc6 mid-year

Revision ID: h0600a1b2c3d
Revises: g0200a1b2c3d
Create Date: 2026-11-28 20:00:00

INC-6 (brief INC-06, Data_Dictionary Feedback, KPI Attachment): comments and notes (feedback), files on a KPI
(kpi_attachment, the file kept in the database of the prototype), numbers of outside systems for Auto Rating KPIs
(achievement_feed, design 02 §4), and when each side submitted its Mid-Year rating (goal_sheet, ADR-10).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'h0600a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'g0200a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TZ = sa.DateTime(timezone=True)


def upgrade() -> None:
    op.add_column('goal_sheet', sa.Column('my_self_submitted_at', TZ, nullable=True))
    op.add_column('goal_sheet', sa.Column('my_l1_submitted_at', TZ, nullable=True))
    op.create_table(
        'feedback',
        sa.Column('feedback_id', sa.Integer(), primary_key=True),
        sa.Column('goal_sheet_id', sa.String(20), sa.ForeignKey('goal_sheet.goal_sheet_id', ondelete='CASCADE'), nullable=False),
        sa.Column('kpi_code', sa.String(10), sa.ForeignKey('kpi.kpi_code'), nullable=True),
        sa.Column('phase', sa.String(8), nullable=False),
        sa.Column('from_emp_code', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=False),
        sa.Column('from_role', sa.String(20), nullable=False),
        sa.Column('on_behalf_of', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=True),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', TZ, nullable=False),
    )
    op.create_index('ix_feedback_goal_sheet_id', 'feedback', ['goal_sheet_id'])
    op.create_table(
        'kpi_attachment',
        sa.Column('attachment_id', sa.Integer(), primary_key=True),
        sa.Column('goal_sheet_id', sa.String(20), sa.ForeignKey('goal_sheet.goal_sheet_id', ondelete='CASCADE'), nullable=False),
        sa.Column('kpi_code', sa.String(10), sa.ForeignKey('kpi.kpi_code'), nullable=False),
        sa.Column('phase', sa.String(4), nullable=False),
        sa.Column('side', sa.String(10), nullable=False),
        sa.Column('file_name', sa.String(200), nullable=False),
        sa.Column('file_type', sa.String(10), nullable=False),
        sa.Column('file_size', sa.Integer(), nullable=False),
        sa.Column('uploaded_by', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=False),
        sa.Column('uploaded_at', TZ, nullable=False),
        sa.Column('content', sa.LargeBinary(), nullable=False),
    )
    op.create_index('ix_kpi_attachment_goal_sheet_id', 'kpi_attachment', ['goal_sheet_id'])
    op.create_table(
        'achievement_feed',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('goal_sheet_id', sa.String(20), nullable=False),
        sa.Column('kpi_code', sa.String(10), nullable=False),
        sa.Column('phase', sa.String(4), nullable=False),
        sa.Column('value', sa.Numeric(14, 4), nullable=False),
        sa.Column('source', sa.String(60), nullable=False),
        sa.Column('recorded_at', TZ, nullable=False),
        sa.Column('synced_at', TZ, nullable=True),
    )
    op.create_index('ix_achievement_feed_goal_sheet_id', 'achievement_feed', ['goal_sheet_id'])


def downgrade() -> None:
    op.drop_table('achievement_feed')
    op.drop_table('kpi_attachment')
    op.drop_table('feedback')
    op.drop_column('goal_sheet', 'my_l1_submitted_at')
    op.drop_column('goal_sheet', 'my_self_submitted_at')
