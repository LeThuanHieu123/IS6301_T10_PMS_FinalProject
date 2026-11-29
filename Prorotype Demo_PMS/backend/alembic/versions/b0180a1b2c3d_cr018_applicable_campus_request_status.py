"""cr018 Cơ sở áp dụng of a template; status of a campus request; campus template without Withdrawn

Revision ID: b0180a1b2c3d
Revises: a0400a1b2c3d
Create Date: 2026-11-23 23:30:00

CR-018 (decision 0018, docs v18):
- template_applicable_campus: the campuses that use a template (BR-38.9). Templates already there get the campuses that
  have a campus row (published) or every active campus (Draft), and each published version records them in its content;
- campus_request.result → status (Waiting Approval / Approved / Rejected / Withdrawn, BR-41.1); a waiting request had
  result empty;
- campus_template: Withdrawn is no longer a status of a template at a campus (BR-41.4): such rows become Revoked.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'b0180a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'a0400a1b2c3d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'template_applicable_campus',
        sa.Column('template_code', sa.String(10), sa.ForeignKey('template.template_code', ondelete='CASCADE'), primary_key=True),
        sa.Column('org_code', sa.String(12), sa.ForeignKey('org_unit.org_code'), primary_key=True),
    )
    op.execute("""
        INSERT INTO template_applicable_campus (template_code, org_code)
        SELECT DISTINCT template_code, org_code FROM campus_template
    """)
    op.execute("""
        INSERT INTO template_applicable_campus (template_code, org_code)
        SELECT t.template_code, o.org_code FROM template t CROSS JOIN org_unit o
        WHERE o.org_type = 'Campus' AND o.status = 'Active'
          AND NOT EXISTS (SELECT 1 FROM campus_template c WHERE c.template_code = t.template_code)
    """)
    op.execute("""
        UPDATE template_version v SET content = jsonb_set(v.content::jsonb, '{applicable_campus_codes}',
            COALESCE((SELECT jsonb_agg(a.org_code ORDER BY a.org_code) FROM template_applicable_campus a
                      WHERE a.template_code = v.template_code), '[]'::jsonb))
    """)
    op.alter_column('campus_request', 'result', new_column_name='status')
    op.execute("UPDATE campus_request SET status = 'Waiting Approval' WHERE status IS NULL")
    op.alter_column('campus_request', 'status', nullable=False)
    op.execute("UPDATE campus_template SET status = 'Revoked' WHERE status = 'Withdrawn'")


def downgrade() -> None:
    op.execute("UPDATE campus_request SET status = NULL WHERE status = 'Waiting Approval'")
    op.alter_column('campus_request', 'status', nullable=True)
    op.alter_column('campus_request', 'status', new_column_name='result')
    op.drop_table('template_applicable_campus')
