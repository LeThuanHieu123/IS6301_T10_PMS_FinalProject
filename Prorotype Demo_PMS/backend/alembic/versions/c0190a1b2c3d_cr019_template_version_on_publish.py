"""cr019 template version only once published

Revision ID: c0190a1b2c3d
Revises: b0180a1b2c3d
Create Date: 2026-11-24 01:00:00

CR-019 (decision 0019 B3, docs v18 Data_Dictionary Template.version): a template has no version until its first
publish (v1); publish again after Revoke adds 1. Templates never published (no template_version row) lose their 1.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'c0190a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'b0180a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('template', 'version', existing_type=sa.Integer(), nullable=True, server_default=None)
    op.execute('UPDATE template SET version = NULL WHERE NOT EXISTS '
               '(SELECT 1 FROM template_version v WHERE v.template_code = template.template_code)')


def downgrade() -> None:
    op.execute('UPDATE template SET version = 1 WHERE version IS NULL')
    op.alter_column('template', 'version', existing_type=sa.Integer(), nullable=False)
