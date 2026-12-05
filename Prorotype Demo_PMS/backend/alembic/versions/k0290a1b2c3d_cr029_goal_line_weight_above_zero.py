"""cr029 goal line weight above zero

Revision ID: k0290a1b2c3d
Revises: j0260a1b2c3d
Create Date: 2026-12-05 09:00:00

CR-029 vòng 3 (decision 0032 F1; BR-02.5, DR-10): goal sheet không có dòng KRA hay KPI trọng số 0%. Template vẫn được để
0% (BR-02.1); services/goal/build.py bỏ dòng 0% khi giao, và CHECK này chặn mọi đường khác ghi dòng 0% vào goal_line.
"""
from typing import Sequence, Union

from alembic import op

revision: str = 'k0290a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'j0260a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint('ck_goal_line_weight_above_zero', 'goal_line', 'kra_weight > 0 AND weight_in_kra > 0')


def downgrade() -> None:
    op.drop_constraint('ck_goal_line_weight_above_zero', 'goal_line', type_='check')
