"""Menu 2.1 KRA (PM-04): list, create, edit the name, Kích hoạt / Hủy kích hoạt. A KRA has no weight and no rubric
(BR-03.1). Active / Inactive is the normal on / off of the library (BR-42.1, decision 0014 B2, spec/statuses.yaml KRA);
a KRA whose KPI sits in a Published template cannot be switched off (like its KPI, BR-42.2; CR-014 mục 1).
KRA are never deleted (PM-04: C R U). Mô tả có định dạng, không bắt buộc, tối đa 1.000 chữ (CR-015 mục 4)."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core import actions, rich_text, stamps, state_machine
from app.core.context import Actor
from app.core.errors import NotFound, RuleError
from app.core.permissions import grants
from app.data.library_tables import Kpi, Kra
from app.services.library import library_actions
from app.services.library.library_codes import new_kra_code

ENTITY = 'KRA'
DESCRIPTION_MAX = 1000


def row(db: Session, actor: Actor, k: Kra) -> dict:
    n = db.scalar(select(func.count()).select_from(Kpi).where(Kpi.kra_code == k.kra_code))
    return {'kra_code': k.kra_code, 'kra_name': k.kra_name, 'description': k.description, 'status': k.status, 'kpi_count': n,
            'addable': k.status == 'Active',          # an Inactive KRA is not added to a template (CR-014 mục 1)
            'allowed_actions': actions.allowed_actions(db, actor, library_actions.KRA_ACTIONS, k, set()),
            'blocked': actions.blocked_reasons(db, actor, library_actions.KRA_ACTIONS, k, set()), **stamps.out(db, k)}


def list_kras(db: Session, actor: Actor) -> dict:
    return {'rows': [row(db, actor, k) for k in db.scalars(select(Kra).order_by(Kra.kra_code))],
            'can_create': bool(grants(actor, 'PM-04', 'C'))}


def get(db: Session, code: str) -> Kra:
    k = db.get(Kra, code)
    if k is None:
        raise NotFound('Không có KRA này')
    return k


def _fields(d: dict) -> tuple[str, str | None]:
    """Name (required, Text(100)) and description of the form; every problem under its input."""
    name = (d.get('kra_name') or '').strip()
    e = {}
    if not name or len(name) > 100:
        e['kra_name'] = 'Tên KRA bắt buộc' if not name else 'Tên KRA tối đa 100 ký tự'
    if (msg := rich_text.error(d.get('description'), DESCRIPTION_MAX, 'Mô tả')):
        e['description'] = msg
    if e:
        raise RuleError('PM-04', 'Chưa lưu được KRA: ' + '; '.join(e.values()), e)
    return name, rich_text.clean(d.get('description'))


def create(db: Session, actor: Actor, d: dict) -> dict:
    name, description = _fields(d)
    k = Kra(kra_code=new_kra_code(db), kra_name=name, description=description)
    state_machine.transition(db, ENTITY, k, k.kra_code, 'create_kra', actor, 'CHR')     # - → Active
    db.add(k)
    db.flush()
    return row(db, actor, k)


def rename(db: Session, actor: Actor, code: str, d: dict) -> dict:
    k = get(db, code)
    actions.ensure(db, actor, library_actions.EDIT, k, set())
    k.kra_name, k.description = _fields(d)
    db.flush()
    return row(db, actor, k)


def activate(db: Session, actor: Actor, code: str) -> dict:
    k = get(db, code)
    actions.ensure(db, actor, library_actions.KRA_ACTIVATE, k, set())
    state_machine.transition(db, ENTITY, k, code, 'activate_kra', actor, 'CHR')
    db.flush()
    return row(db, actor, k)


def inactivate(db: Session, actor: Actor, code: str) -> dict:
    k = get(db, code)
    actions.ensure(db, actor, library_actions.KRA_INACTIVATE, k, set())
    state_machine.transition(db, ENTITY, k, code, 'inactivate_kra', actor, 'CHR')
    db.flush()
    return row(db, actor, k)
