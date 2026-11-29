"""v9.3: designation no longer stores a template (templates list their designations, Q-13)

Revision ID: b93a0c1d2e4f
Revises: 267b09f35d73
Create Date: 2026-11-10

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = 'b93a0c1d2e4f'
down_revision: Union[str, Sequence[str], None] = '267b09f35d73'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column('designation', 'template_code')


def downgrade() -> None:
    op.add_column('designation', sa.Column('template_code', sa.String(length=10), nullable=True))
