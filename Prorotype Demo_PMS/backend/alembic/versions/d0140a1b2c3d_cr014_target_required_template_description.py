"""cr014 KPI target required, template description

Revision ID: d0140a1b2c3d
Revises: c0110a1b2c3d
Create Date: 2026-11-19 22:00:00

CR-014 (decision 0014 B3, B4): kpi.target NOT NULL (Data_Dictionary: target required; the two blank sample targets are
filled by the seed: ACA-06 = 80, COM-04 = 4, the same numbers here for a database seeded before CR-014) and the
prototype column template.description (Text(1500), optional; physical_overrides.yaml).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'd0140a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'c0110a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("UPDATE kpi SET target = 80 WHERE kpi_code = 'ACA-06' AND target IS NULL")
    op.execute("UPDATE kpi SET target = 4 WHERE kpi_code = 'COM-04' AND target IS NULL")
    op.alter_column('kpi', 'target', existing_type=sa.Numeric(precision=14, scale=4), nullable=False)
    op.add_column('template', sa.Column('description', sa.String(length=1500), nullable=True))


def downgrade() -> None:
    op.drop_column('template', 'description')
    op.alter_column('kpi', 'target', existing_type=sa.Numeric(precision=14, scale=4), nullable=True)
