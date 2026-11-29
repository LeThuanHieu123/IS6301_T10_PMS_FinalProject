"""INC-4 scenarios (start from reset-demo; real service calls with the right actor), sheet Local_Config_CR:

S-CAMPUS2026  14/01/2026, after S-TPL2026: 10/01 C02 (EMP-041) sends REQ-001 (rubric COM-01 lowered), EMP-007
              approves (Approved, waits for Apply); 12/01 C04 (EMP-060) sends REQ-002 (KRA-03 40%, KRA-01 40%), EMP-011
              rejects; 14/01 C04 sends REQ-003 (KRA-03: COM-02 60%, COM-01 40%), EMP-012 approves; then on 14/01 the
              Campus HR of each campus presses Apply on every template (bản gốc v1; C02 TPL-TCH and C04 TPL-AST the
              approved version), and the system gives the goal sheets 2026 at each Apply (v19, decision 0022 B1, B2).
S-REQ2026     25/04/2026, after S-GOAL2026 (INC-5: goal sheets given 14/01, decision 0022 B6), so after S-CAMPUS2026
              too: 20/03 C05 (EMP-069) sends REQ-004 (TPL-NAS without OPS-02: OPS-01 60%,
              OPS-03 40%), withdraws it on 25/03; 20/04 C03 (EMP-050) sends REQ-005 (TPL-TCH KRA-01 + ACA-05: ACA-01 50%,
              ACA-02 20%, ACA-05 30%), still waiting. Moving the clock to 02/05/2026 lets the job reject it (TS-27.2).
"""
import datetime as dt
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs, stamps
from app.core.auth import actor_for
from app.data.access_tables import UserAccount
from app.data.campus_tables import CampusRequest
from app.data.template_tables import CampusTemplate
from app.scenarios.inc2_cycle import campus_hr
from app.scenarios.inc3_library import publish_2026
from app.scenarios.registry import Scenario, register
from app.services.campus import apply, items, review, send, state
from app.services.template.weights import pct

APPLIED_ON = dt.date(2026, 1, 14)               # Local_Config_CR v19: every campus Applies on 14/01
LOWER_COM01 = {'1A': '4.6', '1B': '4.4', '2A': '4.2', '2B': '4.0', '3A': '4.0', '3B': '3.8', '4A': '3.6', '4B': '3.3', '5A': '3.0',
               '5B': None}


def actor_of(db: Session, emp: str):
    return actor_for(db, db.scalar(select(UserAccount.username).where(UserAccount.emp_code == emp)))


def form_of(content: dict, weights: dict[str, str] | None = None, drop: tuple[str, ...] = (), add: dict | None = None) -> dict:
    """Proposal form from a content: weights {KRA-03 or COM-02: '60'}, KPI to drop, KPI to add {KRA-01: [(ACA-05, '30')]}."""
    w = weights or {}
    kras = []
    for k in content['kras']:
        kpis = [{'kpi_code': p['kpi_code'], 'weight_in_kra': w.get(p['kpi_code'], p['weight_in_kra'])}
                for p in k['kpis'] if p['kpi_code'] not in drop]
        kpis += [{'kpi_code': c, 'weight_in_kra': v} for c, v in (add or {}).get(k['kra_code'], [])]
        kras.append({'kra_code': k['kra_code'], 'kra_weight': w.get(k['kra_code'], k['kra_weight']), 'kpis': kpis})
    return {'kras': kras, 'rubrics': {}}


def lowered_com01(content: dict) -> list[dict]:
    """REQ-001: COM-01 of C02 one step lower (xlsx: 1A from 4.6, 3A = 4.0; the other levels 0.2 lower, brief INC-04)."""
    old = items.kpis(content)['COM-01'][1]['rubric']
    out = []
    for i, lv in enumerate(old):
        head = lv['description'].split(':')[0]
        frm, above = LOWER_COM01[lv['level_code']], (LOWER_COM01[old[i - 1]['level_code']] if i else None)
        f, a = (pct(Decimal(x)) if x else None for x in (frm, above))
        text = (f'{head}: từ {f} điểm / 5 trở lên' if not a else f'{head}: dưới {a} điểm / 5' if not f else
                f'{head}: đúng {f} điểm / 5' if f == a else f'{head}: từ {f} điểm / 5 đến dưới {a} điểm / 5')
        out.append({'level_code': lv['level_code'], 'enabled': lv['enabled'] == 'Y', 'range_from': frm, 'description': text})
    return out


def _ct(db: Session, code: str, org: str) -> CampusTemplate:
    return state.row(db, code, org)


def _send(db: Session, emp: str, code: str, org: str, form: dict, note: str | None = None) -> CampusRequest:
    hr, ct = actor_of(db, emp), _ct(db, code, org)
    with stamps.acting(db, hr):
        out = send.proposal_outcome(db, hr, ct, {**form, 'note': note, 'revision': ct.revision}, check=False)
    return db.get(CampusRequest, out['req_code'])


def _review(db: Session, emp: str, req: CampusRequest, reason: str | None = None, approve: bool = True) -> None:
    chr_ = actor_of(db, emp)
    with stamps.acting(db, chr_):
        if approve:
            review.approve(db, chr_, req, reason)
        else:
            review.reject(db, chr_, req, reason, {})


def apply_all(db: Session) -> None:
    """14/01: the Campus HR of each campus presses Apply on every template of the cycle (the approved version where a
    request was approved); the system gives goals at each Apply (decision 0022 B1)."""
    for ct in db.scalars(select(CampusTemplate).order_by(CampusTemplate.org_code, CampusTemplate.template_code)):
        approved = ct.status == 'Approved'
        hr = actor_of(db, REQUESTER[(ct.template_code, ct.org_code)]) if approved else actor_for(db, campus_hr(db, ct.org_code))
        with stamps.acting(db, hr):
            apply.apply(db, hr, ct, 'approved' if approved else 'follow', ct.revision)


REQUESTER = {('TPL-TCH', 'C02'): 'EMP-041', ('TPL-AST', 'C04'): 'EMP-060'}


def campus_2026(db: Session) -> None:
    publish_2026(db)
    jobs.advance_to(db, dt.date(2026, 1, 10))
    tch = state.latest(db, 'TPL-TCH')
    form = form_of(tch)
    form['rubrics'] = {'COM-01': lowered_com01(tch)}
    req = _send(db, 'EMP-041', 'TPL-TCH', 'C02', form, '<p>Khảo sát phụ huynh ở C02 mới triển khai năm đầu</p>')
    _review(db, 'EMP-007', req, 'Đồng ý cho năm 2026')
    jobs.advance_to(db, dt.date(2026, 1, 12))
    ast = state.latest(db, 'TPL-AST')
    req = _send(db, 'EMP-060', 'TPL-AST', 'C04', form_of(ast, {'KRA-03': '40', 'KRA-01': '40'}))
    _review(db, 'EMP-011', req, 'Teaching Quality là trọng tâm của trợ giảng, không giảm dưới 50%', approve=False)
    jobs.advance_to(db, dt.date(2026, 1, 14))
    req = _send(db, 'EMP-060', 'TPL-AST', 'C04', form_of(ast, {'COM-02': '60', 'COM-01': '40'}),
                '<p>Gửi lại sau khi sửa: giữ trọng số KRA, cả 2 tầng đủ 100%</p>')
    _review(db, 'EMP-012', req)
    apply_all(db)


def requests_2026(db: Session, not_submitted: tuple[str, ...] | None = None) -> None:
    from app.scenarios.inc5_goal import NOT_SUBMITTED, goals_2026  # INC-5: goals submitted in February (decision 0020 B2, 0022 B6)
    goals_2026(db, not_submitted or NOT_SUBMITTED)
    jobs.advance_to(db, dt.date(2026, 3, 20))
    nas = state.latest(db, 'TPL-NAS')
    req = _send(db, 'EMP-069', 'TPL-NAS', 'C05', form_of(nas, {'OPS-01': '60', 'OPS-03': '40'}, drop=('OPS-02',)))
    jobs.advance_to(db, dt.date(2026, 3, 25))
    hr = actor_of(db, 'EMP-069')
    with stamps.acting(db, hr):
        review.withdraw(db, hr, req, 'để rà lại số liệu')
    jobs.advance_to(db, dt.date(2026, 4, 20))
    tch = state.latest(db, 'TPL-TCH')
    _send(db, 'EMP-050', 'TPL-TCH', 'C03', form_of(tch, {'ACA-01': '50', 'ACA-02': '20'}, add={'KRA-01': [('ACA-05', '30')]}))


register(Scenario('S-CAMPUS2026', 'Campus HR Apply template, REQ-001 duyệt, REQ-002 từ chối, REQ-003 duyệt (Local_Config_CR), sau S-TPL2026',
                  dt.date(2026, 1, 14), campus_2026, 'INC-4'))
register(Scenario('S-REQ2026', 'REQ-004 C05 tự rút, REQ-005 C03 đang chờ ngày 25/04/2026 (TS-24.1, TS-27, TS-39), sau S-GOAL2026',
                  dt.date(2026, 4, 25), requests_2026, 'INC-4'))
