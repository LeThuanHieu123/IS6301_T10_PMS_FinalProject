"""Goal lines from a template content (the bản đang dùng of a campus, campus_snapshot.content; for the 2025 data the
content of the bản gốc). The only place that writes goal lines (design 02 §3): copied once, never read back from the
library or the template afterwards (BR-39.1).

- Every KRA - KPI of the content becomes a line (BR-02.5, docs v26): no KRA or KPI is 0% since then (DR-10: refused when
  the template or the campus version is saved). A 0% KRA or KPI is still skipped here as a safety net, and the database
  refuses a goal line at 0% (CHECK ck_goal_line_weight_above_zero, CR-029 vòng 3).
- Rubric levels keep level_code, enabled, range_from, range_to, description and the two "still default" flags (numbers
  as text, not rounded), so the goal sheet shows the rubric with the same table as menu 2.2.
- `keep_viewed` = {kpi_code: when the employee opened its rubric} kept through a re-apply for the KPIs that did not
  change (decision 0020 B4)."""
import datetime as dt

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core import codes
from app.data.campus_tables import CampusSnapshot
from app.data.goal_tables import GoalLine, GoalSheet
from app.services.campus import items
from app.services.template.weights import dec

LEVEL_KEYS = ('level_code', 'enabled', 'range_from', 'range_to', 'description', 'is_default_range', 'is_default_desc')


def sheet_code(db: Session, year: int, emp_code: str) -> str:
    """GS-<year>-<number of the employee code> (DR-44, docx 7.1): EMP-022 in 2026 -> GS-2026-022."""
    base = f'GS-{year}-{emp_code.split("-")[-1]}'
    return codes.yearly(base, db.scalars(select(GoalSheet.goal_sheet_id).where(GoalSheet.goal_sheet_id.like(f'{base}%'))))


def lines_of(content: dict) -> list[dict]:
    out = []
    for kra_order, k in enumerate(content['kras'], start=1):
        if dec(k['kra_weight']) == 0:
            continue                                                    # DR-10 (v26: refused on save; safety net)
        for kpi_order, p in enumerate(k['kpis'], start=1):
            if dec(p['weight_in_kra']) == 0:
                continue                                                # DR-10 (v26: refused on save; safety net)
            out.append({'kpi_code': p['kpi_code'], 'kra_code': k['kra_code'], 'kra_name': k['kra_name'], 'kpi_name': p['kpi_name'],
                        'kra_order': kra_order, 'kpi_order': kpi_order, 'kra_weight': dec(k['kra_weight']),
                        'weight_in_kra': dec(p['weight_in_kra']), 'target': dec(p['target']), 'unit': p.get('unit'),
                        'progress_type': p['progress_type'], 'direction': p['direction'], 'cumulative': p.get('cumulative') or 'N',
                        'auto_rating': p['auto_rating'], 'rubric': [{x: lv.get(x) for x in LEVEL_KEYS} for lv in p['rubric']]})
    return out


GOAL_FIELDS = ('kra_code', 'kra_name', 'kpi_name', 'kra_weight', 'weight_in_kra', 'target', 'unit', 'progress_type', 'direction',
               'cumulative', 'auto_rating')


def same_goals(a: dict, b: dict) -> bool:
    """Would contents a and b give the same goal lines? KRA / KPI, names, weights, target, attributes, rubric; not the
    order of the lines (decision 0021 B2). Example: TPL-TCH v2 only adds designation DES-SRT -> same goals."""
    la, lb = {x['kpi_code']: x for x in lines_of(a)}, {x['kpi_code']: x for x in lines_of(b)}
    return la.keys() == lb.keys() and all(
        all(la[k][f] == lb[k][f] for f in GOAL_FIELDS) and len(la[k]['rubric']) == len(lb[k]['rubric'])
        and items.same_rubric(la[k]['rubric'], lb[k]['rubric']) for k in la)


def write_lines(db: Session, gs: GoalSheet, content: dict, keep_viewed: dict[str, dt.datetime] | None = None) -> None:
    db.execute(delete(GoalLine).where(GoalLine.goal_sheet_id == gs.goal_sheet_id))
    for line in lines_of(content):
        db.add(GoalLine(goal_sheet_id=gs.goal_sheet_id, rubric_viewed_at=(keep_viewed or {}).get(line['kpi_code']), **line))
    db.flush()


def lines(db: Session, gs: GoalSheet) -> list[GoalLine]:
    q = select(GoalLine).where(GoalLine.goal_sheet_id == gs.goal_sheet_id).order_by(GoalLine.kra_order, GoalLine.kpi_order)
    return list(db.scalars(q))


def source_label(db: Session, snap: CampusSnapshot) -> str:
    """source_version as Data_Dictionary shows it: 'TPL-TCH v1 (C01, Applied)'. v19 (decision 0022 B2): a version is in use
    only once Applied, with or without a campus part, so the status is always Applied (C02 with rubric COM-01 riêng:
    'TPL-TCH v1 (C02, Applied)'; its campus part shows on the lines)."""
    return f'{snap.template_code} v{snap.base_version} ({snap.org_code}, Applied)'
