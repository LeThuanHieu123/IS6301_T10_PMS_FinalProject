"""Menu 2.1 KPI (PM-04, BR-42): list, detail, create (Draft), save, Kích hoạt (Draft or Inactive), Hủy kích hoạt.
On / off is the normal management of the library (BR-42.1, decision 0014 B2).

Who sees what: Corporate HR every KPI and manages them (BR-42.1); Campus HR reads Active KPIs only
(Menu_Structure 2.1 "Campus HR (xem KPI Active)"); L1 / Employee have no menu 2 (PM-04 has no grant for them)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, stamps, state_machine
from app.core.context import Actor
from app.core.errors import Forbidden, NotFound, RuleError
from app.core.permissions import Granted, grants
from app.data.library_tables import Kpi, Kra
from app.services.library import kpi_rules, library_actions
from app.services.library.library_codes import new_kpi_code
from app.services.template import kpi_follow

ENTITY = 'KPI'


def sees_all(found: list[Granted]) -> bool:
    return any(g.role == 'CHR' for g in found)


def get(db: Session, code: str) -> Kpi:
    k = db.get(Kpi, code)
    if k is None:
        raise NotFound('Không có KPI này')
    return k


def num(v):
    return None if v is None else float(v)


def used_in(db: Session, found: list[Granted], kpi_code: str):
    """Templates holding the KPI that the viewer may see: Campus HR never sees a Draft template (DR-04)."""
    return [t for t in kpi_rules.templates_using(db, kpi_code) if sees_all(found) or t.status in ('Published', 'Revoked')]


def row(db: Session, actor: Actor, found: list[Granted], k: Kpi) -> dict:
    kra = db.get(Kra, k.kra_code)
    used = len(used_in(db, found, k.kpi_code))
    return {'kpi_code': k.kpi_code, 'kra_code': k.kra_code, 'kra_name': kra.kra_name, 'kpi_name': k.kpi_name, 'description': k.description,
            'unit': k.unit, 'progress_type': k.progress_type, 'direction': k.direction, 'cumulative': k.cumulative,
            'target': num(k.target), 'achievement_input': k.achievement_input, 'data_source': k.data_source,
            'status': k.status, 'template_count': used, 'addable': k.status == 'Active',      # BR-01.1: only Active KPIs go into a template
            'allowed_actions': actions.allowed_actions(db, actor, library_actions.KPI_ACTIONS, k, set()),
            'blocked': actions.blocked_reasons(db, actor, library_actions.KPI_ACTIONS, k, set()), **stamps.out(db, k)}


def list_kpis(db: Session, actor: Actor, found: list[Granted]) -> dict:
    q = select(Kpi).order_by(Kpi.kpi_code)
    if not sees_all(found):
        q = q.where(Kpi.status == 'Active')
    return {'rows': [row(db, actor, found, k) for k in db.scalars(q)], 'can_create': bool(grants(actor, 'PM-04', 'C'))}


def detail(db: Session, actor: Actor, found: list[Granted], code: str) -> dict:
    k = get(db, code)
    if k.status != 'Active' and not sees_all(found):
        raise Forbidden('PM-04', f'Campus HR chỉ xem KPI Active; {code} đang {k.status} (Menu_Structure 2.1)')
    used = used_in(db, found, k.kpi_code)
    return {**row(db, actor, found, k), 'locked_fields': kpi_rules.locked_fields(db, k),
            'templates': [{'template_code': t.template_code, 'template_name': t.template_name, 'status': t.status,
                           'version': t.version} for t in used]}


def _refuse(errors: dict[str, str]) -> None:
    if errors:
        code = ('BR-42.3' if 'cumulative' in errors else 'BR-42.4' if 'BR-42.4' in errors.get('direction', '')
                else 'BR-42.2' if any('BR-42.2' in m for m in errors.values()) else 'PM-04')
        raise RuleError(code, 'Chưa lưu được KPI: ' + '; '.join(errors.values()), errors)


def check(db: Session, d: dict) -> dict:
    """Checks of a new KPI without saving (dialog "Tạo KPI mới" of a template, saved with the template)."""
    _refuse(kpi_rules.field_errors(db, kpi_rules.clean(d), None))
    return {'ok': True}


def make(db: Session, actor: Actor, d: dict) -> Kpi:
    """New KPI in the library, status Draft, no weight (BR-42.1, BR-03.3); code made here (DR-44)."""
    v = kpi_rules.clean(d)
    _refuse(kpi_rules.field_errors(db, v, None))
    k = Kpi(kpi_code=new_kpi_code(db, v['kra_code']), **v)
    state_machine.transition(db, ENTITY, k, k.kpi_code, 'create_kpi', actor, 'CHR')    # - → Draft, before it is added
    db.add(k)
    db.flush()
    return k


def create(db: Session, actor: Actor, found: list[Granted], d: dict) -> dict:
    return detail(db, actor, found, make(db, actor, d).kpi_code)


def update(db: Session, actor: Actor, found: list[Granted], code: str, d: dict) -> dict:
    k = get(db, code)
    actions.ensure(db, actor, library_actions.EDIT, k, set())
    v = kpi_rules.clean({**d, 'kra_code': d.get('kra_code') or k.kra_code})
    _refuse({**kpi_rules.field_errors(db, v, k), **kpi_rules.lock_errors(db, k, v)})
    before_target, before_type = k.target, k.progress_type
    for f in kpi_rules.FIELDS:
        if f != 'kra_code':
            setattr(k, f, v[f])
    kpi_follow.follow(db, k, before_target, before_type)        # Draft / Revoked templates using the KPI
    db.flush()
    return detail(db, actor, found, code)


def activate(db: Session, actor: Actor, found: list[Granted], code: str) -> dict:
    k = get(db, code)
    actions.ensure(db, actor, library_actions.ACTIVATE, k, set())
    state_machine.transition(db, ENTITY, k, code, 'activate_kpi', actor, 'CHR')       # Draft or Inactive → Active
    db.flush()
    return detail(db, actor, found, code)


def inactivate(db: Session, actor: Actor, found: list[Granted], code: str) -> dict:
    k = get(db, code)
    actions.ensure(db, actor, library_actions.INACTIVATE, k, set())
    state_machine.transition(db, ENTITY, k, code, 'inactivate_kpi', actor, 'CHR')
    db.flush()
    return detail(db, actor, found, code)
