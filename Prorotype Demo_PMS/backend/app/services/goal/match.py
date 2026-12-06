"""Which template fits an employee when goals are given (SP3 Check Assigned Goal, docx 4.5), in one cycle.

A template fits when it is Published, lists the employee's designation (DR-20) and lists his campus in the Cơ sở áp
dụng of its last published version (BR-38.9), and the template at the campus in that cycle is not Revoked (BR-38.5,
BR-38.10; v19: one row per cycle, decision 0022 B2):
  - exactly one fits and the campus pressed Apply on it in the cycle (bản đang dùng) -> Assigned from it (BR-13.1, BR-39.1);
  - exactly one fits but the campus has not pressed Apply on it yet (New, Waiting Approval, Approved, Rejected without a
    bản đang dùng) -> not given yet (NOT_APPLIED): no goal sheet, no Exception, nobody told; the Apply gives it
    (decision 0022 B1). Example: 2 librarians of TPL-009 at C03, TPL-009 still New at C03.
  - none fits (no template, or only a Revoked one) -> Exception "chưa có template", Corporate HR and the Campus HR are told
    (BR-14.2, decision 0022 B4);
  - two or more fit (applied or not) -> Exception "trùng template", the Campus HR picks one (BR-14.1).
"""
from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.campus_tables import CampusSnapshot
from app.data.org_tables import Designation, Employee
from app.data.template_tables import CampusTemplate, Template, TemplateDesignation
from app.services.campus import state

NO_TEMPLATE, MULTIPLE, NOT_APPLIED = 'no_template', 'multiple_templates', 'not_applied'
RESULT_LABEL = {None: 'Đã giao', NO_TEMPLATE: 'Chưa có template', MULTIPLE: 'Trùng template', NOT_APPLIED: 'Chưa giao'}


@dataclass
class Match:
    snapshot: CampusSnapshot | None = None          # set when the employee gets goals (exactly one applied template)
    reason: str | None = None                       # NO_TEMPLATE / MULTIPLE (Exception) or NOT_APPLIED (no goal sheet)
    candidates: list[str] = field(default_factory=list)   # templates that fit (MULTIPLE: the Campus HR picks one)
    note: str = ''
    will_apply: bool = False                        # preview only: the template being Applied (not yet in force)


def _designation_name(db: Session, code: str) -> str:
    d = db.get(Designation, code)
    return d.name_en if d else code


def _applies_at(db: Session, code: str, org: str) -> bool:
    return org in (state.latest(db, code).get('applicable_campus_codes') or [])


def templates_of(db: Session, designation: str, statuses: tuple[str, ...]) -> list[str]:
    q = (select(Template.template_code).join(TemplateDesignation, TemplateDesignation.template_code == Template.template_code)
         .where(TemplateDesignation.designation_code == designation, Template.status.in_(statuses)).order_by(Template.template_code))
    return list(db.scalars(q))


def campus_row(db: Session, code: str, org: str, cycle_id: int) -> CampusTemplate | None:
    return state.row_in(db, code, org, cycle_id)


def fitting(db: Session, emp: Employee, cycle_id: int) -> list[CampusTemplate]:
    """Rows (in the cycle) of the templates that fit the employee now (Published, designation, Cơ sở áp dụng, not Revoked)."""
    out = []
    for code in templates_of(db, emp.designation_code, ('Published',)):
        ct = campus_row(db, code, emp.org_code, cycle_id)
        if ct is not None and ct.status != 'Revoked' and _applies_at(db, code, emp.org_code):
            out.append(ct)
    return out


def _who(db: Session, emp: Employee) -> str:
    return f'{_designation_name(db, emp.designation_code)} ở {emp.org_code}'


def resolve(db: Session, emp: Employee, cycle_id: int, applying: int | None = None) -> Match:
    """applying = id of the campus row being Applied right now (preview of the confirm box: it counts as applied)."""
    rows = fitting(db, emp, cycle_id)
    codes = [ct.template_code for ct in rows]
    who = _who(db, emp)
    if len(rows) > 1:
        return Match(reason=MULTIPLE, candidates=codes,
                     note=f'Trùng template: {", ".join(codes)} cùng áp cho {who}. Campus HR chọn một template (BR-14.1)')
    if len(rows) == 1:
        ct = rows[0]
        if ct.current_snapshot_id is not None:
            return Match(snapshot=db.get(CampusSnapshot, ct.current_snapshot_id), candidates=codes)
        if applying is not None and ct.id == applying:
            return Match(candidates=codes, will_apply=True)
        return Match(reason=NOT_APPLIED, candidates=codes,
                     note=f'{ct.template_code} chưa Apply ở {emp.org_code}: campus bấm Apply ở menu 2.2 thì nhân viên này được giao '
                          '(decision 0022 B1)')
    revoked = [c for c in templates_of(db, emp.designation_code, ('Revoked',)) if _applies_at(db, c, emp.org_code)]
    if revoked:
        return Match(reason=NO_TEMPLATE, note=f'{", ".join(revoked)} đang Revoked: chưa có template dùng được cho {who}, '
                                              'đã báo Corporate HR và Campus HR (BR-38.5, BR-14.2)')
    return Match(reason=NO_TEMPLATE, note=f'Chưa có template cho {who}: đã báo Corporate HR bổ sung và Campus HR (BR-14.2)')


def explain(db: Session, emp: Employee, kept_reason: str, cycle_id: int) -> str:
    """Why an Exception goal sheet is where it is, said from the same reason as its label (kept_reason, what the last
    Apply found) and never empty (G4.5 F4). When templates changed since, it says what to do now. Example: GS-2026-047
    was "Trùng template" (TPL-TCH, TPL-SRT); Corporate HR took DES-SRT off TPL-TCH -> "Nay chỉ còn TPL-SRT…"."""
    m = resolve(db, emp, cycle_id)
    if m.reason == kept_reason:
        return m.note
    who = _who(db, emp)
    if m.snapshot is not None:
        code = m.snapshot.template_code
        if kept_reason == MULTIPLE:
            return f'Nay chỉ còn {code} dùng được cho {who}: Campus HR giao lại thủ công, chọn {code} (BR-14.1)'
        return f'Nay đã có {code} dùng được cho {who}: campus bấm Apply {code} ở menu 2.2 thì nhân viên này được giao (BR-14.2)'
    if m.reason == NOT_APPLIED:
        return f'Nay đã có {m.candidates[0]} cho {who} nhưng campus chưa Apply: bấm Apply ở menu 2.2 thì nhân viên này được giao (BR-14.2)'
    if m.reason == MULTIPLE:
        return (f'Nay {", ".join(m.candidates)} cùng áp cho {who}: Campus HR chọn một template ở menu 3 (Giao lại template, '
                'BR-14.1)')
    return f'Nay không còn trùng template. {m.note}'
