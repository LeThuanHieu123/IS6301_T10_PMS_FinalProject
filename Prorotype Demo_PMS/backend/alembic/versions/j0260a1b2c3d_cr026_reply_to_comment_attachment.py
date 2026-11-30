"""cr026 reply_to, comment attachment

Revision ID: j0260a1b2c3d
Revises: i0250a1b2c3d
Create Date: 2026-11-30 09:00:00

CR-026 (decision 0028, Data_Dictionary v23): trả lời nhiều tầng (feedback.reply_to_id, BR-16.5) và file kèm comment
(comment_attachment, BR-16.7). feedback.parent_id is now the direct parent (CR-025 replies point at the root: tier 1, no
change of data needed).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'j0260a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'i0250a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('feedback', sa.Column('reply_to_id', sa.Integer(), sa.ForeignKey('feedback.feedback_id', ondelete='SET NULL'), nullable=True))
    op.create_table(
        'comment_attachment',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('feedback_id', sa.Integer(), sa.ForeignKey('feedback.feedback_id', ondelete='CASCADE'), nullable=False),
        sa.Column('file_name', sa.String(200), nullable=False),
        sa.Column('mime_type', sa.String(100), nullable=False),
        sa.Column('size_bytes', sa.Integer(), nullable=False),
        sa.Column('uploaded_by', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=False),
        sa.Column('uploaded_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('content', sa.LargeBinary(), nullable=False),
    )
    op.create_index('ix_comment_attachment_feedback_id', 'comment_attachment', ['feedback_id'])


def downgrade() -> None:
    op.drop_index('ix_comment_attachment_feedback_id', table_name='comment_attachment')
    op.drop_table('comment_attachment')
    for _ in range(2):                  # CR-025 had one tier: a tier-3 reply moves up to the root, two steps at most
        op.execute('UPDATE feedback f SET parent_id = p.parent_id FROM feedback p '
                   'WHERE f.parent_id = p.feedback_id AND p.parent_id IS NOT NULL')
    op.drop_column('feedback', 'reply_to_id')
