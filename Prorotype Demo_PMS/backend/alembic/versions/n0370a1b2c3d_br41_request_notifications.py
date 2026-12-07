"""br41 request notifications

Revision ID: n0370a1b2c3d
Revises: m0340a1b2c3d
Create Date: 2026-12-06 21:00:00

Docs v29 (decision 0037, BR-41.7, BR-41.8, DR-33 now 23 types): two notification types of menu 8.4 for the requests of
menu 2.2, added to the catalogue (services/notify/catalog.py). A database seeded before gets them switched on with the
default content; a fresh database gets all 23 from the seed.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'n0370a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'm0340a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

NEW_TYPES = [
    ('REQUEST_SUBMITTED', 'Campus {campus} gửi yêu cầu {mã yêu cầu} ({template}) chờ duyệt ở menu 2.2, tab Yêu cầu sửa đổi.',
     '["Corporate HR"]'),                                                                     # BR-41.7
    ('REQUEST_REJECTED', 'Yêu cầu {mã yêu cầu} ({template}) bị từ chối: {lý do}.', '["Campus HR"]'),   # BR-41.8
]


def upgrade() -> None:
    conn = op.get_bind()
    for code, template, recipients in NEW_TYPES:
        conn.execute(sa.text(
            "INSERT INTO notification_setting (event_code, enabled, template, offset_days, recipients, updated_by, updated_at) "
            "SELECT :code, 'Y', :template, NULL, CAST(:recipients AS jsonb), 'EMP-004', now() "
            "WHERE EXISTS (SELECT 1 FROM notification_setting) ON CONFLICT (event_code) DO NOTHING"),
            {'code': code, 'template': template, 'recipients': recipients})


def downgrade() -> None:
    op.execute("DELETE FROM notification_setting WHERE event_code IN ('REQUEST_SUBMITTED', 'REQUEST_REJECTED')")
