"""Publish and Revoke of a template bản gốc (BR-38.2, BR-38.3, BR-38.6; docx 5.2 B).

Publish (Draft → Published, or Revoked → Published with version + 1) only when the two tiers are 100%, every KPI is
Active, every rubric follows the range rule and Cơ sở áp dụng has a campus (v18). It freezes the content into
template_version and gives each campus of Cơ sở áp dụng the status New in the cycle it works on (v19, one row per
cycle, campus/rows.py): a campus without a row there gets one (carrying the bản đang dùng of its cycle before); a campus
that has one goes Revoked → New and keeps its base version (the bản đang dùng stays until the campus acts, BR-40.3). A
campus with no running cycle gets its row when it activates one. A campus taken out of Cơ sở áp dụng stays Revoked and no
longer sees the template (BR-38.10). Revoke (Published → Revoked, reason required) moves every campus row of a running
cycle to Revoked (rows of Closed cycles stay as history); a request still waiting becomes Withdrawn (BR-41.4, v18). Both
campus steps are the system's (actor SYS)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock, state_machine
from app.core.context import SYSTEM, Actor
from app.core.errors import RuleError
from app.core.permissions import Granted
from app.data.config_tables import AppraisalCycle
from app.data.template_tables import CampusTemplate, Template, TemplateVersion
from app.services.campus import cycle_of, review, rows, state
from app.services.cycle.stage import RUNNING
from app.services.template import content, revision, template_actions
from app.services.template.templates import ENTITY, detail, get

CAMPUS = 'Campus Template'


def _running_rows(db: Session, code: str) -> list[CampusTemplate]:
    """Rows of the template in cycles still running (a Closed cycle keeps its rows as history)."""
    q = (select(CampusTemplate).join(AppraisalCycle, AppraisalCycle.id == CampusTemplate.cycle_id)
         .where(CampusTemplate.template_code == code, AppraisalCycle.status.in_(RUNNING))
         .order_by(CampusTemplate.org_code, CampusTemplate.cycle_id))
    return list(db.scalars(q))


def publish(db: Session, actor: Actor, found: list[Granted], code: str, rev: int | None) -> dict:
    t = get(db, code)
    revision.check(t, rev)                         # DR-05 first, then the rules of Publish
    actions.ensure(db, actor, template_actions.PUBLISH, t, set())
    if t.version is None:
        t.version = 1                                      # first publish: v1 (decision 0019 B3)
    elif t.status == 'Revoked':
        t.version += 1                                     # BR-38.6: publish lại thì version + 1
    state_machine.transition(db, ENTITY, t, code, 'publish_template', actor, 'CHR')
    t.published_by, t.published_date = actor.emp_code, clock.today(db)
    t.revoked_by = t.revoked_at = t.revoke_reason = None   # the revoke stays in History (audit log)
    db.add(TemplateVersion(template_code=code, version=t.version, content=content.build(db, t), published_at=clock.now(db),
                           published_by=actor.emp_code))
    db.flush()                                             # the new version is the one a new row starts from
    for org in content.applicable_campus_codes(db, code):  # BR-38.9, BR-38.10: only the campuses of Cơ sở áp dụng
        cycle = cycle_of.working(db, org)
        if cycle is None:
            continue                                       # no running cycle: its activation makes the row (BR-40.7)
        ct = state.row_in(db, code, org, cycle.id)
        if ct is None:
            rows.new_row(db, code, org, cycle, 'publish_template')
            continue
        state_machine.transition(db, CAMPUS, ct, f'{code}/{org}', 'publish_template', SYSTEM, 'SYS', to='New')
        ct.revision += 1                                   # DR-05
    revision.bump(t)
    db.flush()
    return detail(db, actor, found, code)


def revoke(db: Session, actor: Actor, found: list[Granted], code: str, rev: int | None, reason: str | None) -> dict:
    t: Template = get(db, code)
    revision.check(t, rev)
    actions.ensure(db, actor, template_actions.REVOKE, t, set())
    why = (reason or '').strip()
    if not why:
        raise RuleError('PM-06', 'Ghi lý do Revoke', {'reason': 'Ghi lý do Revoke (lưu ở History)'})
    state_machine.transition(db, ENTITY, t, code, 'revoke_template', actor, 'CHR', reason=why)
    t.revoked_by, t.revoked_at, t.revoke_reason = actor.emp_code, clock.now(db), why
    for ct in _running_rows(db, code):
        if ct.status == 'Revoked':                         # a campus taken out of Cơ sở áp dụng earlier (BR-38.10)
            continue
        waiting = ct.status == 'Waiting Approval'
        state_machine.transition(db, CAMPUS, ct, f'{code}/{ct.org_code}', 'revoke_template', SYSTEM, 'SYS')
        if waiting:                                        # BR-41.4 (v18): the campus is Revoked, the request Withdrawn
            review.withdrawn_by_revoke(db, ct)
        ct.revision += 1                                   # DR-05: a Campus HR screen open on it must reload
    revision.bump(t)
    db.flush()
    return detail(db, actor, found, code)
