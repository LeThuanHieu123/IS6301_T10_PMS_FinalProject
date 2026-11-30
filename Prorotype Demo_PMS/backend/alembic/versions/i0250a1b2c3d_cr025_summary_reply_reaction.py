"""cr025 summary, reply, reaction

Revision ID: i0250a1b2c3d
Revises: h0600a1b2c3d
Create Date: 2026-11-29 20:00:00

CR-025 (decision 0027, Data_Dictionary v22): trả lời comment một cấp (feedback.parent_id, BR-16.5), cảm xúc
(comment_reaction, BR-16.6), tab Tổng kết (review_summary, BR-47.1) và file của tab Tổng kết
(kpi_attachment.kpi_code cho phép trống, BR-47.2).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'i0250a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'h0600a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TZ = sa.DateTime(timezone=True)


def upgrade() -> None:
    op.add_column('feedback', sa.Column('parent_id', sa.Integer(), sa.ForeignKey('feedback.feedback_id', ondelete='CASCADE'), nullable=True))
    op.create_index('ix_feedback_parent_id', 'feedback', ['parent_id'])
    op.alter_column('kpi_attachment', 'kpi_code', existing_type=sa.String(10), nullable=True)
    op.create_table(
        'comment_reaction',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('feedback_id', sa.Integer(), sa.ForeignKey('feedback.feedback_id', ondelete='CASCADE'), nullable=False),
        sa.Column('emp_code', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=False),
        sa.Column('reaction', sa.String(8), nullable=False),
        sa.Column('reacted_at', TZ, nullable=False),
        sa.UniqueConstraint('feedback_id', 'emp_code'),
    )
    op.create_index('ix_comment_reaction_feedback_id', 'comment_reaction', ['feedback_id'])
    op.create_table(
        'review_summary',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('goal_sheet_id', sa.String(20), sa.ForeignKey('goal_sheet.goal_sheet_id', ondelete='CASCADE'), nullable=False),
        sa.Column('phase', sa.String(4), nullable=False),
        sa.Column('side', sa.String(10), nullable=False),
        sa.Column('achievements', sa.Text(), nullable=False, server_default=''),
        sa.Column('strengths', sa.Text(), nullable=False, server_default=''),
        sa.Column('challenges', sa.Text(), nullable=False, server_default=''),
        sa.Column('improvements', sa.Text(), nullable=False, server_default=''),
        sa.Column('action_plan', sa.Text(), nullable=False, server_default=''),
        sa.Column('saved_by', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=False),
        sa.Column('on_behalf_of', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=True),
        sa.Column('saved_at', TZ, nullable=False),
        sa.UniqueConstraint('goal_sheet_id', 'phase', 'side'),
    )
    op.create_index('ix_review_summary_goal_sheet_id', 'review_summary', ['goal_sheet_id'])


def downgrade() -> None:
    op.drop_table('review_summary')
    op.drop_table('comment_reaction')
    op.execute('DELETE FROM kpi_attachment WHERE kpi_code IS NULL')          # files of the Tổng kết tab have no KPI to go back to
    op.alter_column('kpi_attachment', 'kpi_code', existing_type=sa.String(10), nullable=False)
    op.execute('DELETE FROM feedback WHERE parent_id IS NOT NULL')           # replies need the column
    op.drop_index('ix_feedback_parent_id', table_name='feedback')
    op.drop_column('feedback', 'parent_id')
