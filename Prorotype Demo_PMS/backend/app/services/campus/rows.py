"""Making the rows "template at a campus in a cycle" (v19, decision 0022 B2, statuses.yaml Campus Template):

- Corporate HR publishes (first time or again) while the campus runs a cycle: the row of the cycle the campus works on
  goes New (made if missing). A campus with no running cycle gets nothing now: its next activation makes the row.
- A campus activates a cycle (policy fixed): every Published template whose last Cơ sở áp dụng lists the campus gets a
  New row in that cycle (BR-40.7).
A new row carries the bản đang dùng of the newest earlier cycle of the campus that has one (version it builds on, campus
part, snapshot): pressing Apply uses it again without approval. Example: C02 used TPL-TCH v1 + rubric COM-01 riêng in
CYC-2026; on activating CYC-2027 the TPL-TCH row of C02 is New and carries v1 + rubric COM-01."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import state_machine
from app.core.context import SYSTEM
from app.data.config_tables import AppraisalCycle
from app.data.template_tables import CampusTemplate, Template
from app.services.campus import state

CAMPUS = 'Campus Template'


def carried_from(db: Session, code: str, org: str, cycle: AppraisalCycle) -> CampusTemplate | None:
    """The row of the newest earlier cycle of the campus with a bản đang dùng (decision 0022 B2: "bản local đã được duyệt
    và dùng ở previous cycle"; an Approved version never Applied is not carried)."""
    q = (select(CampusTemplate).join(AppraisalCycle, AppraisalCycle.id == CampusTemplate.cycle_id)
         .where(CampusTemplate.template_code == code, CampusTemplate.org_code == org, CampusTemplate.cycle_id != cycle.id,
                CampusTemplate.current_snapshot_id.is_not(None), AppraisalCycle.appraisal_year <= cycle.appraisal_year)
         .order_by(AppraisalCycle.appraisal_year.desc(), AppraisalCycle.id.desc()))
    return db.scalars(q).first()


def new_row(db: Session, code: str, org: str, cycle: AppraisalCycle, event: str) -> CampusTemplate:
    """A New row of the template at the campus in `cycle` (event publish_template or activate_cycle, actor SYS)."""
    prev = carried_from(db, code, org, cycle)
    ct = CampusTemplate(template_code=code, org_code=org, cycle_id=cycle.id,
                        base_version=prev.base_version if prev else state.latest_version(db, code),
                        override_lines=list(prev.override_lines or []) if prev else [],
                        carried_snapshot_id=prev.current_snapshot_id if prev else None)
    state_machine.transition(db, CAMPUS, ct, f'{code}/{org}', event, SYSTEM, 'SYS',
                             reason=f'{cycle.cycle_code}' + (': mang sang bản đang dùng của chu kỳ trước' if prev else ''))
    db.add(ct)
    return ct


def on_activate(db: Session, cycle: AppraisalCycle) -> int:
    """Called by services/cycle/activate after the policy is fixed: New rows for every Published template of the campus."""
    made = 0
    for t in db.scalars(select(Template).where(Template.status == 'Published').order_by(Template.template_code)):
        if cycle.org_code not in (state.latest(db, t.template_code).get('applicable_campus_codes') or []):
            continue
        if state.row_in(db, t.template_code, cycle.org_code, cycle.id) is None:
            new_row(db, t.template_code, cycle.org_code, cycle, 'activate_cycle')
            made += 1
    db.flush()
    return made
