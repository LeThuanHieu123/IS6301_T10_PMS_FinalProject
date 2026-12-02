"""inc8 normalization

Revision ID: k0800a1b2c3d
Revises: j0260a1b2c3d
Create Date: 2026-12-01 21:00:00

INC-8 (brief INC-08 "INC-8" mục Dữ liệu): tables already in the spec (Data_Dictionary Guideline Distribution, Normalization
Record; physical_overrides.yaml extra_tables normalization_level, normalization_setting, extra column
normalization_record.cycle_id). Rows are loaded by the seed (app/data/seed/norm_seed.py), not here.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'k0800a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'j0260a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'normalization_level',
        sa.Column('level_code', sa.String(8), primary_key=True),
        sa.Column('name', sa.String(40), nullable=False),
        sa.Column('pct', sa.Numeric(6, 4), nullable=False, unique=True),
        sa.Column('sort', sa.Integer(), nullable=False),
    )
    op.create_table(
        'guideline_distribution',
        sa.Column('level_code', sa.String(2), sa.ForeignKey('rating_scale.level_code'), primary_key=True),
        sa.Column('standard_share', sa.Numeric(5, 4), nullable=False),
        sa.Column('tolerance', sa.Numeric(5, 4), nullable=False),
    )
    op.create_table(
        'normalization_setting',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('min_pool_size', sa.Integer(), nullable=False),
    )
    op.create_table(
        'normalization_record',
        sa.Column('norm_id', sa.Integer(), primary_key=True),
        sa.Column('cycle_id', sa.Integer(), sa.ForeignKey('appraisal_cycle.id'), nullable=False),
        sa.Column('cycle_code', sa.String(12), nullable=False),
        sa.Column('scope_type', sa.String(10), nullable=False),
        sa.Column('pool_or_emp', sa.String(12), nullable=False),
        sa.Column('level_code', sa.String(8), sa.ForeignKey('normalization_level.level_code'), nullable=False),
        sa.Column('suggested_level', sa.String(8), nullable=True),
        sa.Column('reason', sa.String(500), nullable=False),
        sa.Column('round_no', sa.Integer(), nullable=False),
        sa.Column('applied_by', sa.String(10), sa.ForeignKey('employee.emp_code'), nullable=False),
        sa.Column('status', sa.String(10), nullable=False),
        sa.UniqueConstraint('cycle_id', 'scope_type', 'pool_or_emp'),
    )


def downgrade() -> None:
    op.drop_table('normalization_record')
    op.drop_table('normalization_setting')
    op.drop_table('guideline_distribution')
    op.drop_table('normalization_level')
