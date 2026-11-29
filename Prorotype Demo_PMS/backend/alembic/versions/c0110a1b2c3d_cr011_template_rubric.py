"""cr011 rubric chung of a template

Revision ID: c0110a1b2c3d
Revises: 55804dc650bd
Create Date: 2026-11-19 13:40:00

CR-011 (decision 0011 A1, DR-47): table template_rubric_line (10 levels of the rubric chung of a template) and column
template.rubric_status (Default / Customized). Templates already in the database get the Rating_Scale levels.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c0110a1b2c3d'
down_revision: Union[str, Sequence[str], None] = '55804dc650bd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('template', sa.Column('rubric_status', sa.String(length=12), nullable=False, server_default='Default'))
    op.create_table(
        'template_rubric_line',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('template_code', sa.String(length=10), nullable=False),
        sa.Column('level_code', sa.String(length=2), nullable=False),
        sa.Column('enabled', sa.String(length=1), nullable=False),
        sa.Column('range_from', sa.Numeric(precision=14, scale=4), nullable=True),
        sa.Column('range_to', sa.Numeric(precision=14, scale=4), nullable=True),
        sa.Column('description', sa.String(length=500), nullable=False),
        sa.Column('is_default_range', sa.String(length=1), nullable=False),
        sa.Column('is_default_desc', sa.String(length=1), nullable=False),
        sa.ForeignKeyConstraint(['level_code'], ['rating_scale.level_code']),
        sa.ForeignKeyConstraint(['template_code'], ['template.template_code'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('template_code', 'level_code'),
    )
    op.execute("""INSERT INTO template_rubric_line (template_code, level_code, enabled, range_from, range_to, description,
                                                   is_default_range, is_default_desc)
                  SELECT t.template_code, s.level_code, 'Y', s.default_from, s.default_to, s.default_description, 'Y', 'Y'
                  FROM template t CROSS JOIN rating_scale s""")
    op.alter_column('template', 'rubric_status', server_default=None)


def downgrade() -> None:
    op.drop_table('template_rubric_line')
    op.drop_column('template', 'rubric_status')
