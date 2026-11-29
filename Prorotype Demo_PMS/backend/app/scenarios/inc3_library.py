"""INC-3 scenario (start from reset-demo; real service calls with the right actor).

S-TPL2026  05/01/2026: the 2026 cycles are open (S-CYC2026, 02/01/2026), then the Corporate HR named in sheet
           Template_Library (EMP-004) publishes the 8 templates marked Published on the date of the sheet: 8 templates
           Published v1, each with 5 campus rows New; TPL-DRAFT stays Draft. INC-4 and INC-5 start from here.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs, stamps
from app.core.auth import actor_for
from app.core.dates import parse_vn
from app.core.permissions import grants
from app.data.access_tables import UserAccount
from app.data.seed.library_seed import BY, DATE, STATUS
from app.data.seed.loader import rows
from app.data.template_tables import Template
from app.scenarios.inc2_cycle import open_2026
from app.scenarios.registry import Scenario, register
from app.services.template import publish

SHEET = [c for c in rows('Template_Library', r'TPL-[A-Z]+') if c[STATUS] == 'Published']
PUBLISHED_ON = parse_vn(SHEET[0][DATE])                      # 05/01/2026


def publish_2026(db: Session) -> None:
    open_2026(db)
    jobs.advance_to(db, PUBLISHED_ON)
    for c in SHEET:
        hr = actor_for(db, db.scalar(select(UserAccount.username).where(UserAccount.emp_code == c[BY])))
        t = db.get(Template, c[0])
        with stamps.acting(db, hr):                          # Cập nhật = EMP-004 on 05/01/2026, like History (CR-017)
            publish.publish(db, hr, grants(hr, 'PM-05', 'A'), c[0], t.revision)


register(Scenario('S-TPL2026', 'Corporate HR EMP-004 publish 8 template v1 (Template_Library), sau S-CYC2026',
                  PUBLISHED_ON, publish_2026, 'INC-3'))
