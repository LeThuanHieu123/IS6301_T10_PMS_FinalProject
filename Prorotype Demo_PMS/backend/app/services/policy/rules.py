"""Checks when saving or switching on an Appraisal Policy: BR-35.3 (one Active policy per campus and year),
BR-35.4 (field checks, TS-30.1). The code is made by the system, so it is unique by construction (DR-15, DR-44).
Each check returns {field: message} so the form shows the reason under the right input."""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import rich_text
from app.data.config_tables import AppraisalPolicy, AppraisalPolicyCampus
from app.data.org_tables import OrgUnit


def field_errors(db: Session, d: dict, creating: bool) -> dict[str, str]:
    """d holds the policy fields (+ change_reason); BR-35.4."""
    e = {}
    name = (d.get('policy_name') or '').strip()
    if not name:
        e['policy_name'] = 'Tên policy bắt buộc'
    elif len(name) > 80:
        e['policy_name'] = 'Tên policy tối đa 80 ký tự'                    # Data_Dictionary Text(80), G4.2 F4
    if (msg := rich_text.error(d.get('description'), 500, 'Mô tả')):          # letters, with format (CR-015 mục 4)
        e['description'] = msg
    year = d.get('appraisal_year')
    if year is None:
        e['appraisal_year'] = 'Năm đánh giá bắt buộc'
    elif creating and not 2000 <= year <= 2099:
        e['appraisal_year'] = 'Năm đánh giá có 4 chữ số (2000 - 2099), vì mã policy có năm (BR-35.11)'
    campuses = d.get('campuses') or []
    real = set(db.scalars(select(OrgUnit.org_code).where(OrgUnit.org_type == 'Campus')))
    if not campuses:
        e['campuses'] = 'Chọn ít nhất một campus áp dụng'
    elif not set(campuses) <= real:
        e['campuses'] = 'Chỉ chọn campus (C01 - C05)'
    w = d.get('self_weight')
    if w is None or Decimal(str(w)) != Decimal(str(w)).to_integral_value() or not 0 <= Decimal(str(w)) <= 100:
        e['self_weight'] = 'Tỷ lệ self phải là số nguyên từ 0 đến 100 (BR-35.4)'
    ext = d.get('self_ext_max_days')
    if ext is None or ext < 0:
        e['self_ext_max_days'] = 'Số ngày gia hạn không được âm (BR-35.4)'
    if d.get('l1_late_last_date') is None:
        e['l1_late_last_date'] = 'Hạn chấm tối đa của L1 bắt buộc (BR-35.4)'
    lock, resub = d.get('goal_lock_days'), d.get('goal_resubmit_days')
    if lock is None or lock < 1:
        e['goal_lock_days'] = 'Số ngày khóa ít nhất là 1 (BR-35.4)'
    if resub is None or resub < 1:
        e['goal_resubmit_days'] = 'Số ngày Submit lại ít nhất là 1 (BR-35.4)'
    elif lock is not None and lock >= 1 and resub >= lock:
        e['goal_resubmit_days'] = f'Số ngày Submit lại ({resub}) phải nhỏ hơn số ngày khóa ({lock}) (BR-35.4)'
    if not (d.get('change_reason') or '').strip():
        e['change_reason'] = 'Ghi lý do thay đổi (BR-35.9)'
    return e


def duplicates(db: Session, policy_code: str, year: int, campuses: list[str]) -> list[tuple[str, str]]:
    """(campus, other Active policy of the same year that already has it) (BR-35.3)."""
    q = (select(AppraisalPolicyCampus.org_code, AppraisalPolicy.policy_code)
         .join(AppraisalPolicy, AppraisalPolicy.policy_code == AppraisalPolicyCampus.policy_code)
         .where(AppraisalPolicy.is_active == 'Y', AppraisalPolicy.appraisal_year == year,
                AppraisalPolicy.policy_code != policy_code, AppraisalPolicyCampus.org_code.in_(campuses))
         .order_by(AppraisalPolicyCampus.org_code))
    return [(c, p) for c, p in db.execute(q)]


def duplicate_message(dups: list[tuple[str, str]]) -> str:
    by_policy: dict[str, list[str]] = {}
    for campus, other in dups:
        by_policy.setdefault(other, []).append(campus)
    parts = [f'{", ".join(cs)} đã thuộc {p}' for p, cs in sorted(by_policy.items())]
    return 'Trùng campus với policy Active cùng năm: ' + '; '.join(parts) + ' (BR-35.3)'
