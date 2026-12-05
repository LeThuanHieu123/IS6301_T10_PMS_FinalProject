"""merge cr029 and inc8 heads

Revision ID: l0301a1b2c3d
Revises: k0290a1b2c3d, k0800a1b2c3d
Create Date: 2026-12-05 18:00:00

Merge of PR #3 (INC-7a, 7b, 8) into main (CR-028, CR-029): both branches grew from j0260a1b2c3d, main with the CHECK on
goal line weights (k0290a1b2c3d), PR #3 with the Normalization tables (k0800a1b2c3d). This revision only joins the two
heads; it changes no table.
"""
from typing import Sequence, Union

revision: str = 'l0301a1b2c3d'
down_revision: Union[str, Sequence[str], None] = ('k0290a1b2c3d', 'k0800a1b2c3d')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
