"""Menu 3 list (brief INC-05 screen 1, DR-36; v19 decision 0022 B3): the employees of the chosen cycle. Rows by scope
(Corporate HR all; Campus HR his campus except goal sheets of a Campus HR; L1 his direct reports; Employee his own).
For HR, the eligible people with no goal sheet are rows too: "Chưa giao" while the cycle still gives goals (the template
of the campus is not Applied yet), "Không được giao" after the Mid-Year close (decision 0023 B1). Each row says its card
(pending / not_given / assigned / submitted; decision 0024 B4), its Employee Category (Academic / Non-Academic) and, when "trùng template", the
templates to pick from. No Apply button here: the system gives goals when the campus presses Apply at menu 2.2.
The reader's own goal sheet comes first (decision 0024 B5); Corporate HR also gets the campuses of the campus selector (B1)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock, stamps
from app.core.context import Actor
from app.core.permissions import Granted
from app.core.roles import campus_hr_codes
from app.core.scope import goal_sheet_filter_any, org_subtree
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Designation, Employee, OrgUnit
from app.services.cycle.options import campus_options, cycle_options
from app.services.cycle.stage import RUNNING
from app.services.goal import assign, cycles, goal_actions, match
from app.services.org.people import display_name

RELATION_LABEL = {'self': 'Của tôi', 'team': 'Direct report', 'campus': 'Campus mình', 'all': 'Mọi campus'}
PENDING, ASSIGNED, SUBMITTED = 'pending', 'assigned', 'submitted'
NOT_GIVEN_CARD = 'not_given'           # own card, shown only when there is one (decision 0024 B4)
NOT_GIVEN = 'Không được giao'          # still no goal sheet after the Mid-Year close (BR-13.3, DR-24; decision 0023 B1)


def relation(rel: set[str], scopes: set[str]) -> str:
    """"Campus mình" only for a reader whose grant is his campus (Campus HR); Corporate HR (grant all, at HQ every campus
    is under him) reads the other rows as "Mọi campus" (DR-36, G4.5 F3)."""
    for r in ('self', 'team'):
        if r in rel:
            return RELATION_LABEL[r]
    return RELATION_LABEL['campus'] if 'campus' in rel and 'campus' in scopes else RELATION_LABEL['all']


def due_of(gs: GoalSheet):
    """The deadline the row shows: hạn Submit lại after a re-apply, else hạn nộp mục tiêu (BR-13.2, BR-39.4)."""
    return gs.resubmit_due if gs.reapplied_at and gs.resubmit_due else gs.goal_due


def card_of(status: str | None) -> str:
    if status in (None, 'Exception'):
        return PENDING
    return ASSIGNED if status == 'Assigned' else SUBMITTED


def _person(db: Session, emp: Employee) -> dict:
    d = db.get(Designation, emp.designation_code)
    return {'emp_code': emp.emp_code, 'full_name': emp.full_name, 'designation': d.name_en if d else emp.designation_code,
            'category': d.employee_category if d else 'Non-Academic'}


def row(db: Session, actor: Actor, gs: GoalSheet) -> dict:
    emp = db.get(Employee, gs.emp_code)
    rel = goal_actions.relations(db, actor, gs)
    due = due_of(gs)
    note, candidates = None, []
    if gs.status == 'Exception':
        note = match.explain(db, emp, gs.exception_reason, gs.cycle_id)
        if gs.exception_reason == match.MULTIPLE:
            candidates = match.resolve(db, emp, gs.cycle_id).candidates
    scopes = {g.grant.scope for g in goal_actions.readers(actor)}
    return {'goal_sheet_id': gs.goal_sheet_id, 'cycle_code': gs.cycle_code, **_person(db, emp), 'org_code': gs.calibration_pool,
            'template_code': gs.template_code, 'source_version': gs.source_version,
            'l1': display_name(db, gs.l1_emp_code) if gs.l1_emp_code else None,
            'assign_result': match.RESULT_LABEL[gs.exception_reason], 'exception_note': note, 'candidates': candidates,
            'card': card_of(gs.status),
            'submitted_at': gs.goal_submitted_at.astimezone(clock.TZ).date().isoformat() if gs.goal_submitted_at else None,
            'due': due.isoformat() if due else None, 'reapplied': gs.reapplied_at is not None,
            'overdue': bool(due and gs.status == 'Assigned' and clock.today(db) > due),
            'relation': relation(rel, scopes), 'status': gs.status, 'revision': gs.revision, **stamps.out(db, gs),
            'allowed_actions': actions.allowed_actions(db, actor, goal_actions.SHEET_ALL, gs, rel)}


def _closed_note(c: AppraisalCycle, m: match.Match) -> str:
    head = (f'{m.candidates[0]} chưa Apply ở {c.org_code} tới hết ngày đóng Mid-Year {c.my_close_date:%d/%m/%Y}'
            if m.reason == match.NOT_APPLIED else f'Chưa có goal sheet tới hết ngày đóng Mid-Year {c.my_close_date:%d/%m/%Y}')
    return f'{head}: nhân viên này không có mục tiêu và không được đánh giá trong {c.cycle_code} (BR-13.3, DR-24)'


def _not_given(db: Session, c: AppraisalCycle, emp: Employee, rel: str, closed: bool) -> dict:
    """A row with no goal sheet: "Chưa giao" while the campus can still press Apply, "Không được giao" after the Mid-Year close."""
    m = match.resolve(db, emp, c.id)
    note = _closed_note(c, m) if closed else m.note if m.reason == match.NOT_APPLIED else (
        f'Chưa giao: {c.org_code} chưa bấm Apply ở menu 2.2 trong {c.cycle_code} (decision 0022 B1)')
    return {'goal_sheet_id': None, 'cycle_code': c.cycle_code, **_person(db, emp), 'org_code': c.org_code,
            'template_code': None, 'source_version': None, 'l1': display_name(db, emp.reports_to) if emp.reports_to else None,
            'assign_result': NOT_GIVEN if closed else match.RESULT_LABEL[match.NOT_APPLIED], 'exception_note': note,
            'candidates': [], 'card': NOT_GIVEN_CARD if closed else PENDING,
            'submitted_at': None, 'due': None, 'reapplied': False, 'overdue': False, 'relation': rel, 'status': None, 'revision': None,
            'created': None, 'updated': None, 'allowed_actions': []}


def _hr_campuses(db: Session, actor: Actor, scopes: set[str]) -> tuple[list[str], str]:
    """Campuses whose not-given people the reader sees: every campus (Corporate HR) or his own (Campus HR)."""
    campuses = list(db.scalars(select(OrgUnit.org_code).where(OrgUnit.org_type == 'Campus').order_by(OrgUnit.org_code)))
    if 'all' in scopes:
        return campuses, RELATION_LABEL['all']
    if 'campus' in scopes and actor.org_code:
        mine = set(org_subtree(db, actor.org_code))
        return [o for o in campuses if o in mine], RELATION_LABEL['campus']
    return [], ''


def _not_given_rows(db: Session, actor: Actor, scopes: set[str], chosen: str) -> list[dict]:
    orgs, rel = _hr_campuses(db, actor, scopes)
    hidden = set() if 'all' in scopes else set(campus_hr_codes(db)) - {actor.emp_code}   # BR-36.9: not another Campus HR
    out = []
    for org in orgs:
        c = db.scalars(select(AppraisalCycle).where(AppraisalCycle.org_code == org, AppraisalCycle.cycle_code == chosen)
                       .order_by(AppraisalCycle.id.desc())).first()
        if c is None or c.status not in RUNNING:
            continue                                                 # Draft or Closed: nothing waits
        block = cycles.assign_block(c, clock.today(db))           # running but no longer giving goals = after the Mid-Year close
        for emp in assign.campus_people(db, c):
            if emp.emp_code not in hidden and assign.sheet_of(db, c, emp.emp_code) is None:
                own = RELATION_LABEL['self'] if emp.emp_code == actor.emp_code else rel
                out.append(_not_given(db, c, emp, own, block is not None))
    return out


def _codes(db: Session, actor: Actor, scopes: list[str]) -> list[str]:
    q = (select(AppraisalCycle.cycle_code, AppraisalCycle.appraisal_year).join(GoalSheet, GoalSheet.cycle_id == AppraisalCycle.id)
         .where(goal_sheet_filter_any(db, actor, scopes)).distinct())
    found = set(db.execute(q).all())
    orgs, _ = _hr_campuses(db, actor, set(scopes))
    if orgs:                                                         # HR: also the running cycles of their campuses
        found |= set(db.execute(select(AppraisalCycle.cycle_code, AppraisalCycle.appraisal_year)
                                .where(AppraisalCycle.org_code.in_(orgs), AppraisalCycle.status.in_(cycles.OPEN_FOR_GOALS))).all())
    return [c for c, _ in sorted(found, key=lambda x: (-x[1], x[0]))]


def _default(db: Session, actor: Actor, codes: list[str]) -> str | None:
    """Newest running cycle of the reader's campus when it is in the list, else the newest cycle."""
    mine = cycles.running(db, actor.org_code) if actor.org_code else None
    return mine.cycle_code if mine is not None and mine.cycle_code in codes else (codes[0] if codes else None)


def list_sheets(db: Session, actor: Actor, found: list[Granted], cycle_code: str | None) -> dict:
    scopes = [g.grant.scope for g in found]
    codes = _codes(db, actor, scopes)
    chosen = cycle_code if cycle_code in codes else _default(db, actor, codes)
    rows = []
    if chosen:
        q = (select(GoalSheet).where(GoalSheet.cycle_code == chosen, goal_sheet_filter_any(db, actor, scopes))
             .order_by(GoalSheet.calibration_pool, GoalSheet.emp_code))
        rows = [row(db, actor, gs) for gs in db.scalars(q)]
        rows += _not_given_rows(db, actor, set(scopes), chosen)
        rows.sort(key=lambda r: (r['relation'] != RELATION_LABEL['self'], r['org_code'], r['emp_code']))   # own first (B5)
    orgs, _ = _hr_campuses(db, actor, set(scopes))
    return {'cycles': cycle_options(db, codes, actor.org_code), 'cycle': chosen, 'rows': rows,
            'relations': sorted({r['relation'] for r in rows}), 'campuses': campus_options(db, orgs) if len(orgs) > 1 else []}
