"""Menu 2.2 template bản gốc (PM-05 - PM-08, BR-38): list, detail, create (Draft), save, delete.

Who sees what: Corporate HR every template and the bản being edited; Campus HR only Published and Revoked templates
(DR-04) whose last published version lists his campus in Cơ sở áp dụng (v18, BR-38.9, BR-38.10), as last published
(a Revoked template being edited is not shown half done), with the status of his own campus (Menu_Structure, bảng
phạm vi theo role); L1 / Employee have no menu 2. The status of a campus is the one of the chosen cycle (v19: one row per
template + campus + cycle, the cycle selector is the main filter, decision 0022 B2, B3)."""
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core import actions, stamps, state_machine
from app.core.context import Actor
from app.core.errors import Forbidden, NotFound
from app.core.permissions import Granted, grants
from app.core.scope import org_subtree
from app.data.org_tables import Designation
from app.data.template_tables import CampusTemplate, Template
from app.services.campus import cycle_of
from app.services.campus import state as campus_state
from app.services.campus import views as campus_views
from app.services.cycle.options import cycle_options
from app.services.library.library_codes import new_template_code
from app.services.org.people import display_name
from app.services.template import content, revision, structure, template_actions, template_rubric, view
from app.services.template.usage import delete_note, has_submitted_goal

ENTITY = 'Template'
SHOWN_TO_CAMPUS = ('Published', 'Revoked')          # DR-04


def sees_all(found: list[Granted]) -> bool:
    return any(g.role == 'CHR' for g in found)


def get(db: Session, code: str) -> Template:
    t = db.get(Template, code)
    if t is None:
        raise NotFound('Không có template này')
    return t


def campus_rows(db: Session, actor: Actor, found: list[Granted], code: str, cycle_code: str | None = None) -> list[CampusTemplate]:
    """The row of each visible campus in the chosen cycle (else the cycle each campus works on, cycle_of.pick)."""
    orgs = db.scalars(select(CampusTemplate.org_code).where(CampusTemplate.template_code == code).distinct()
                      .order_by(CampusTemplate.org_code))
    mine = None if sees_all(found) else org_subtree(db, actor.org_code)
    out = []
    for org in orgs:
        c = cycle_of.pick(db, org, cycle_code) if mine is None or org in mine else None
        ct = campus_state.row_in(db, code, org, c.id) if c is not None else None
        if ct is not None:
            out.append(ct)
    return out


def own_campus(db: Session, actor: Actor, found: list[Granted], code: str, cycle_code: str | None = None) -> CampusTemplate | None:
    """The bản campus of the Campus HR's own campus in the chosen cycle (INC-4); None for Corporate HR."""
    if sees_all(found):
        return None
    mine = campus_rows(db, actor, found, code, cycle_code)
    return mine[0] if mine else None


def shown_content(db: Session, actor: Actor, found: list[Granted], t: Template, cycle_code: str | None = None) -> tuple[dict, int | None]:
    """(content, version shown): Corporate HR sees the bản being edited (Draft / Revoked) or the published version;
    Campus HR the bản đang dùng of his campus in the cycle (INC-4, BR-40.2), else the one carried from the cycle before,
    else the last published version (BR-40.7)."""
    if sees_all(found) and t.status != 'Published':
        return content.build(db, t), None
    ct = own_campus(db, actor, found, t.template_code, cycle_code)
    if ct is not None:
        return campus_state.shown(db, ct), (ct.base_version if campus_state.reference_id(ct) else t.version)
    v = content.latest(db, t.template_code)
    return (v.content, v.version) if v else (content.build(db, t), None)


def published_campuses(db: Session, code: str) -> list[str]:
    """Cơ sở áp dụng of the last published version (what the campuses see, BR-38.10)."""
    v = content.latest(db, code)
    return list(v.content.get('applicable_campus_codes') or []) if v else []


def _visible(db: Session, actor: Actor, found: list[Granted], t: Template) -> bool:
    if sees_all(found):
        return True
    return t.status in SHOWN_TO_CAMPUS and bool(set(org_subtree(db, actor.org_code)) & set(published_campuses(db, t.template_code)))


def categories(db: Session, codes: list[str]) -> list[str]:
    """Academic / Non-Academic of the designations of a template (Employee Category, the tabs of 2.2 and menu 3)."""
    found = {d.employee_category for d in db.scalars(select(Designation).where(Designation.designation_code.in_(codes)))}
    return [x for x in ('Academic', 'Non-Academic') if x in found]


def row(db: Session, actor: Actor, found: list[Granted], t: Template, cycle_code: str | None = None) -> dict:
    c, _ = shown_content(db, actor, found, t, cycle_code)
    mine = campus_rows(db, actor, found, t.template_code, cycle_code)
    status = t.status if sees_all(found) or not mine else mine[0].status
    names = {d.designation_code: d.name_en for d in db.scalars(select(Designation))}
    allowed = actions.allowed_actions(db, actor, template_actions.ALL, t, set())
    return {'template_code': t.template_code, 'template_name': t.template_name, 'version': t.version, 'revision': t.revision, 'status': status,
            'template_status': t.status, 'designation_codes': c['designation_codes'],
            'designations': [names.get(x, x) for x in c['designation_codes']], 'categories': categories(db, c['designation_codes']),
            'base_version': mine[0].base_version if mine and not sees_all(found) else None,
            'applicable_campus_codes': c.get('applicable_campus_codes') or [] if sees_all(found) else published_campuses(db, t.template_code),
            'kra_count': len(c['kras']), 'kpi_count': sum(len(k['kpis']) for k in c['kras']),
            'published_date': t.published_date.isoformat() if t.published_date else None,
            'published_by': display_name(db, t.published_by) if t.published_by else None,
            'delete_note': delete_note(db, t.template_code) if 'delete' in allowed else None,
            'allowed_actions': allowed, **stamps.out(db, t)}


def cycle_choice(db: Session, actor: Actor, found: list[Granted], cycle_code: str | None) -> tuple[list[str], str | None]:
    """(codes of the cycle selector, chosen code): Campus HR the cycles of his campus, default the cycle his campus works
    on, else the newest (decision 0022 B3). Corporate HR has no cycle selector at 2.2 (the bản gốc has no cycle, decision
    0024 B2): ([], None), each campus shows the cycle it works on (cycle_of.pick)."""
    if sees_all(found):
        return [], None
    mine = set(org_subtree(db, actor.org_code))
    orgs = [o for o in db.scalars(select(CampusTemplate.org_code).distinct()) if o in mine] or [actor.org_code]
    codes = cycle_of.codes(db, orgs)
    if cycle_code in codes:
        return codes, cycle_code
    own = cycle_of.pick(db, actor.org_code) if actor.org_code and not sees_all(found) else None
    return codes, own.cycle_code if own is not None and own.cycle_code in codes else (codes[0] if codes else None)


def list_templates(db: Session, actor: Actor, found: list[Granted], cycle_code: str | None = None) -> dict:
    codes, chosen = cycle_choice(db, actor, found, cycle_code)
    ts = [t for t in db.scalars(select(Template).order_by(Template.template_code)) if _visible(db, actor, found, t)]
    return {'rows': [row(db, actor, found, t, chosen) for t in ts], 'can_create': bool(grants(actor, 'PM-05', 'C')),
            'cycles': cycle_options(db, codes, actor.org_code), 'cycle': chosen}


def detail(db: Session, actor: Actor, found: list[Granted], code: str, cycle_code: str | None = None) -> dict:
    t = get(db, code)
    if not _visible(db, actor, found, t):
        msg = (f'{code} đang Draft: campus chưa thấy template Draft (DR-04)' if t.status not in SHOWN_TO_CAMPUS
               else f'{code} không áp cho campus của bạn (Cơ sở áp dụng, BR-38.9)')
        raise Forbidden('DR-04' if t.status not in SHOWN_TO_CAMPUS else 'BR-38.9', msg)
    codes, chosen = cycle_choice(db, actor, found, cycle_code)
    c, shown = shown_content(db, actor, found, t, chosen)
    ct = own_campus(db, actor, found, code, chosen)
    allowed = actions.allowed_actions(db, actor, template_actions.ALL, t, set())
    names = {d.designation_code: d.name_en for d in db.scalars(select(Designation))}
    return {**row(db, actor, found, t, chosen), 'cycles': cycle_options(db, codes, actor.org_code), 'cycle': chosen,
            'shown_version': shown, 'description': c.get('description'),
            'designation_list': [{'code': x, 'name': names.get(x, x)} for x in c['designation_codes']],
            'revoked_by': display_name(db, t.revoked_by) if t.revoked_by else None,
            'revoked_at': t.revoked_at.date().isoformat() if t.revoked_at else None, 'revoke_reason': t.revoke_reason,
            'has_submitted_goal': has_submitted_goal(db, code), 'rubric_chung': view.rubric_chung(db, c, 'edit_rubric' in allowed),
            'kras': campus_views.mark(view.kras(db, actor, c, 'edit_rubric' in allowed), ct, campus_state.changed_keys(db, ct))
            if ct else view.kras(db, actor, c, 'edit_rubric' in allowed),
            **view.totals(c), 'blocked': actions.blocked_reasons(db, actor, template_actions.ALL, t, set()),
            'campuses': [campus_views.campus_row(db, r) for r in campus_rows(db, actor, found, code, chosen)],
            'campus': campus_views.campus_block(db, actor, ct) if ct else None}


def create(db: Session, actor: Actor, found: list[Granted], d: dict) -> dict:
    """New template: Draft, version 1, code TPL-<n> (DR-44); its rubric chung (CR-011), then each KPI line gets its
    default rubric from it (BR-04.1)."""
    structure.refuse(structure.errors(db, d, set()))
    t = Template(template_code=new_template_code(db), template_name=d['template_name'].strip(), version=None, revision=1)
    state_machine.transition(db, ENTITY, t, t.template_code, 'create_template', actor, 'CHR')
    db.add(t)
    template_rubric.generate(db, t)                 # rubric_status is set here, before the first flush
    db.flush()
    structure.apply(db, actor, t, d)
    return detail(db, actor, found, t.template_code)


def save(db: Session, actor: Actor, found: list[Granted], code: str, d: dict) -> dict:
    """Draft (PM-05 U) or Revoked (PM-06 X, stays Revoked: BR-38.3); never Published (BR-38.2)."""
    t = get(db, code)
    revision.check(t, d.get('revision'))           # DR-05 first: a stale screen must reload before anything else
    actions.ensure(db, actor, template_actions.EDIT, t, set())
    have = {p.kpi_code for p in content.kpi_lines(db, code)}
    structure.refuse(structure.errors(db, d, have, {k.kra_code for k in content.kra_lines(db, code)}))
    structure.apply(db, actor, t, d)
    revision.bump(t)
    db.flush()
    return detail(db, actor, found, code)


def remove(db: Session, actor: Actor, code: str, rev: int | None) -> None:
    """BR-38.7: Draft, or Revoked without submitted goals. The code stays in the audit log and is never given again.
    Goal sheets still Assigned from the template go to Exception "chưa có template" first (decision 0021 B1)."""
    t = get(db, code)
    revision.check(t, rev)
    actions.ensure(db, actor, template_actions.DELETE, t, set())
    state_machine.transition(db, ENTITY, t, code, 'delete_template', actor, 'CHR')
    db.flush()
    from app.services.goal import unassign  # goal sheets build on templates, not the other way round (decision 0021 B1)
    unassign.on_template_delete(db, code)
    db.execute(delete(Template).where(Template.template_code == code))      # lines, rubric, versions, campus rows cascade
    db.expire_all()
