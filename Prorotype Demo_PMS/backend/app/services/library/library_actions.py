"""Buttons of menu 2.1 (PM-04): one Action per button, guarded by the rule that can block it now.
Library rows are not campus data, so every action uses the 'all' scope of PM-04 (CHR CRU/all, CAHR R/all).
Kích hoạt / Hủy kích hoạt of a KRA or a KPI is the normal on / off of the library (BR-42.1, decision 0014 B2)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted
from app.data.library_tables import Kpi, Kra
from app.services.library.kpi_rules import lock_reason, published_codes


def _activate_guard(db: Session, actor: Actor, g: Granted, k: Kpi):
    if k.status not in ('Draft', 'Inactive'):
        return 'TR', f'KPI đang {k.status}: chỉ KPI Draft hoặc Inactive được kích hoạt'
    kra = db.get(Kra, k.kra_code)
    if kra.status != 'Active':
        return 'BR-42.1', f'{kra.kra_code} đang {kra.status}: kích hoạt KRA trước'
    return None


def _inactivate_guard(db: Session, actor: Actor, g: Granted, k: Kpi):
    if k.status != 'Active':
        return 'TR', f'KPI đang {k.status}: chỉ KPI Active được hủy kích hoạt'
    codes = published_codes(db, k.kpi_code)
    return ('BR-42.2', 'Không hủy kích hoạt được. ' + lock_reason(codes)) if codes else None


def kra_published_codes(db: Session, kra_code: str) -> list[str]:
    """Published templates holding a KPI of the KRA (CR-014 mục 1: a KRA is blocked like its KPI, BR-42.2)."""
    kpi_codes = list(db.scalars(select(Kpi.kpi_code).where(Kpi.kra_code == kra_code)))
    return sorted({t for c in kpi_codes for t in published_codes(db, c)})


def _kra_activate_guard(db: Session, actor: Actor, g: Granted, k: Kra):
    return None if k.status == 'Inactive' else ('TR', f'KRA đang {k.status}: chỉ KRA Inactive được kích hoạt')


def _kra_inactivate_guard(db: Session, actor: Actor, g: Granted, k: Kra):
    if k.status != 'Active':
        return 'TR', f'KRA đang {k.status}: chỉ KRA Active được hủy kích hoạt'
    codes = kra_published_codes(db, k.kra_code)
    if codes:
        return 'BR-42.2', (f'Không hủy kích hoạt được. KPI của {k.kra_code} đang nằm trong template Published: '
                           f'{", ".join(codes)}. Revoke các template đó trước (BR-42.2)')
    return None


EDIT = Action('edit', 'PM-04', 'U')
ACTIVATE = Action('activate', 'PM-04', 'U', _activate_guard)
INACTIVATE = Action('inactivate', 'PM-04', 'U', _inactivate_guard)
KPI_ACTIONS = [EDIT, ACTIVATE, INACTIVATE]
KRA_ACTIVATE = Action('activate', 'PM-04', 'U', _kra_activate_guard)
KRA_INACTIVATE = Action('inactivate', 'PM-04', 'U', _kra_inactivate_guard)
KRA_ACTIONS = [EDIT, KRA_ACTIVATE, KRA_INACTIVATE]
