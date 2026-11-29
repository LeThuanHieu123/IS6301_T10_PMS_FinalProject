"""cr020 campus template per cycle

Revision ID: g0200a1b2c3d
Revises: f0500a1b2c3d
Create Date: 2026-11-28 01:00:00

CR-020 (decision 0022 B2, docs v19 Data_Dictionary Campus Template, Campus Request): the template at a campus is one row
per cycle (template + campus + cycle), so a cycle has its own status, bản đang dùng and requests; activating a cycle makes
a New row that carries the bản đang dùng of the cycle before (carried_snapshot_id). Rows made before this revision belong
to the newest activated cycle of their campus (the cycle they were made in: S-CYC2026 activates before S-TPL2026).
Status Approved changes meaning (review CR020_1 F2): in v18 approving set the bản đang dùng at once (Approved = in use with a
campus part); in v19 Approved = approved, waiting for Apply. So a v18 row Approved with a bản đang dùng becomes Applied, and
goal sheets given from it say "(C02, Applied)" instead of "(C02, Approved)".
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'g0200a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'f0500a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

NEWEST = ("(SELECT c.id FROM appraisal_cycle c WHERE c.org_code = {t}.org_code "
          "ORDER BY (c.status <> 'Draft') DESC, c.appraisal_year DESC, c.id DESC LIMIT 1)")


def upgrade() -> None:
    op.add_column('campus_template', sa.Column('cycle_id', sa.Integer(), sa.ForeignKey('appraisal_cycle.id'), nullable=True))
    op.add_column('campus_template', sa.Column('carried_snapshot_id', sa.Integer(),
                                               sa.ForeignKey('campus_snapshot.id', name='fk_campus_template_carried'), nullable=True))
    op.execute(f'UPDATE campus_template SET cycle_id = {NEWEST.format(t="campus_template")}')
    op.alter_column('campus_template', 'cycle_id', nullable=False)
    op.drop_constraint('campus_template_template_code_org_code_key', 'campus_template', type_='unique')
    op.create_unique_constraint('uq_campus_template_cycle', 'campus_template', ['template_code', 'org_code', 'cycle_id'])
    op.add_column('campus_request', sa.Column('cycle_id', sa.Integer(), sa.ForeignKey('appraisal_cycle.id'), nullable=True))
    op.execute(f'UPDATE campus_request SET cycle_id = {NEWEST.format(t="campus_request")}')
    op.alter_column('campus_request', 'cycle_id', nullable=False)
    op.execute("UPDATE campus_template SET status = 'Applied' WHERE status = 'Approved' AND current_snapshot_id IS NOT NULL")
    op.execute("UPDATE goal_sheet SET source_version = replace(source_version, ', Approved)', ', Applied)') "
               "WHERE source_version LIKE '%, Approved)'")
    add_notification_types()


def downgrade() -> None:
    op.execute("DELETE FROM notification_setting WHERE event_code IN ('REQUEST_APPROVED', 'GOAL_SUBMIT_REMINDER', 'TEMPLATE_APPLY_REMINDER')")
    op.drop_column('campus_request', 'cycle_id')
    op.drop_constraint('uq_campus_template_cycle', 'campus_template', type_='unique')
    op.execute('DELETE FROM campus_template a USING campus_template b WHERE a.template_code = b.template_code '
               'AND a.org_code = b.org_code AND a.id < b.id')
    op.create_unique_constraint('campus_template_template_code_org_code_key', 'campus_template', ['template_code', 'org_code'])
    op.drop_column('campus_template', 'carried_snapshot_id')
    op.drop_column('campus_template', 'cycle_id')


NEW_TYPES = [   # CR-021 / decision 0022 B5: added to the catalogue (services/notify/catalog.py) for databases already seeded
    ('REQUEST_APPROVED', 'Yêu cầu {mã yêu cầu} ({template}) đã được duyệt. Bấm Apply ở menu 2.2 để dùng bản đã duyệt và giao mục tiêu.',
     None, '["Campus HR"]'),
    ('GOAL_SUBMIT_REMINDER', 'Nhắc: nộp mục tiêu {chu kỳ}, hạn {hạn}. Vẫn nộp được tới hết {ngày đóng}.', '[-3, 0, 7, 14]', '["Employee"]'),
    ('TEMPLATE_APPLY_REMINDER', 'Còn {số người} nhân viên ở {campus} chưa được giao mục tiêu {chu kỳ} vì template chưa Apply: {template}. '
     'Bấm Apply ở menu 2.2 (tới hết {ngày đóng}).', '[-3, 0, 7, 14]', '["Campus HR"]'),   # decision 0023 B2
]


def add_notification_types() -> None:
    """Only where the catalogue was seeded before (a fresh database gets all 21 from the seed)."""
    conn = op.get_bind()
    for code, template, offsets, recipients in NEW_TYPES:
        conn.execute(sa.text(
            "INSERT INTO notification_setting (event_code, enabled, template, offset_days, recipients, updated_by, updated_at) "
            "SELECT :code, 'Y', :template, CAST(:offsets AS jsonb), CAST(:recipients AS jsonb), 'EMP-004', now() "
            "WHERE EXISTS (SELECT 1 FROM notification_setting) ON CONFLICT (event_code) DO NOTHING"),
            {'code': code, 'template': template, 'offsets': offsets, 'recipients': recipients})
