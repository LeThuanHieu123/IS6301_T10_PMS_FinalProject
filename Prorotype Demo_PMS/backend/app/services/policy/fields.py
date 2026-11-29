"""Editable fields of an Appraisal Policy, their labels (History New / Old) and the stored value of a version."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import rich_text
from app.data.config_tables import AppraisalPolicy, AppraisalPolicyCampus

LABELS = {
    'policy_name': 'Tên policy', 'description': 'Mô tả', 'appraisal_year': 'Năm đánh giá', 'campuses': 'Campus áp dụng',
    'self_weight': 'Tỷ lệ self (%)', 'l1_weight': 'Tỷ lệ L1 (%)', 'self_ext_max_days': 'Số ngày làm việc gia hạn tối đa',
    'l1_late_last_date': 'Hạn chấm tối đa của L1', 'goal_lock_days': 'Số ngày khóa điều chỉnh mục tiêu',
    'goal_resubmit_days': 'Số ngày Submit lại mục tiêu',
}
EDITABLE = [f for f in LABELS if f != 'l1_weight']      # l1_weight = 100 - self_weight, never typed (Data_Dictionary)


def campuses_of(db: Session, policy_code: str) -> list[str]:
    return sorted(db.scalars(select(AppraisalPolicyCampus.org_code).where(AppraisalPolicyCampus.policy_code == policy_code)))


def _plain(v):
    if isinstance(v, Decimal):
        return int(v) if v == v.to_integral_value() else float(v)
    if isinstance(v, dt.date):
        return v.isoformat()
    return v


def values(db: Session, p: AppraisalPolicy) -> dict:
    """Field values as stored in a version row (JSON)."""
    out = {f: _plain(getattr(p, f)) for f in LABELS if f != 'campuses'}
    out['campuses'] = campuses_of(db, p.policy_code)
    return out


def changes(old: dict | None, new: dict) -> list[dict]:
    """Fields that differ between two versions, in label order (History tab)."""
    if old is None:
        return []
    shown = lambda f, v: rich_text.plain(v) or None if f == 'description' else v      # noqa: E731  letters of a formatted text (CR-015)
    return [{'field': f, 'label': LABELS[f], 'old': shown(f, old.get(f)), 'new': shown(f, new.get(f))} for f in LABELS if old.get(f) != new.get(f)]


def from_input(d: dict) -> dict:
    """Form input in the same shape as values(), to compare with the stored version before saving anything."""
    out = {f: _plain(d.get(f)) for f in EDITABLE if f != 'campuses'}
    out['policy_name'] = (d.get('policy_name') or '').strip()
    out['description'] = rich_text.clean(d.get('description'))
    out['self_weight'] = _plain(Decimal(str(d['self_weight']))) if d.get('self_weight') is not None else None
    out['l1_weight'] = 100 - out['self_weight'] if isinstance(out['self_weight'], int) else None
    out['campuses'] = sorted(set(d.get('campuses') or []))
    return out
