"""Calibration Board of one pool (PM-32, BR-25 - BR-28; brief INC-08 "INC-8" màn hình 1 và API `/pools/{cycle_id}/board`).
Numbers are Decimal strings (6 digits, a level percent 4 digits) so the screen never rounds on its own:
- pool numbers: people, ideal mean of the guideline, pool mean, gap, suggested level (none under the minimum, BR-25.2);
- the level of each member: his own record, else the pool record (BR-23.2), but none while he is still Pre-Normalized
  (a late entry never takes the pool level by itself, DR-25; review G4.8 lượt 0 F10);
- distribution before (Year-End Rating) and after (Normalized Rating, or the rating before for nobody normalized yet), with
  the deviation and the warning of each level (BR-27.1) and the people by the guideline as a whole number (CR-033 B4);
- `alert` of a level = what the screen warns about (CR-034, decision 0036 B1, B3, C1): Final (Post Norm) off the guideline
  (post_warn; Final = Actual while nobody has a level) and the campus not published yet (after publish nothing is
  coloured, the deviation is still given); `warn` (Actual) stays for the dashboard of INC-9 (BR-27.2);
- the guideline and the minimum of a published cycle come from its snapshot (BR-27.3, snapshot.py);
- preview: the same with a level being tried, nothing saved (BR-28.1), with the levels off the guideline on Final now and
  with the level tried (CR-034 B12)."""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle
from app.data.org_tables import Designation, OrgUnit
from app.services.normalization import calc, settings, snapshot
from app.services.normalization import pool as P

D6, D4 = Decimal('0.000001'), Decimal('0.0001')


def s6(v: Decimal | None) -> str | None:
    return None if v is None else f'{Decimal(v).quantize(D6):f}'


def s4(v: Decimal | None) -> str | None:
    return None if v is None else f'{Decimal(v).quantize(D4):f}'


def numbers(db: Session, c: AppraisalCycle) -> dict:
    """Pool mean, gap and suggestion on the people in the pool now (BR-26.1, BR-26.2)."""
    g = snapshot.guideline(db, c)
    scores = [gs.pre_norm_score for gs in P.members(db, c)]
    ideal, minimum = calc.ideal_mean(g), snapshot.min_pool_size(db, c)
    return {'guideline': g, 'ideal': ideal, 'min': minimum, 'scores': scores,
            'mean': calc.pool_mean(scores) if scores else None, 'gap': calc.gap(ideal, scores) if scores else None,
            'suggested': calc.suggest(scores, ideal, minimum)}


def _pcts(db: Session, c: AppraisalCycle, try_pool: str | None = None, try_people: dict | None = None) -> dict:
    """{emp_code: (own pct, effective pct)} of every member; `try_*` = levels being previewed (not saved)."""
    rec = P.pool_record(db, c)
    pool_pct = settings.level(db, try_pool).pct if try_pool else (settings.level(db, rec.level_code).pct if rec else None)
    own = {e: settings.level(db, r.level_code).pct for e, r in P.person_records(db, c).items()}
    for e, code in (try_people or {}).items():
        own[e] = settings.level(db, code).pct
    out = {}
    for gs in P.members(db, c):
        mine = own.get(gs.emp_code)
        pending = gs.status == 'Pre-Normalized' and not try_pool and gs.emp_code not in (try_people or {})
        out[gs.emp_code] = (mine, None if pending else calc.resolve(pool_pct, mine))
    return out


def _member(db: Session, gs, e, own: Decimal | None, pct: Decimal | None, late: bool) -> dict:
    d = db.get(Designation, e.designation_code)
    post = calc.post_norm(gs.pre_norm_score, pct) if pct is not None else None
    level = calc.final_level(post) if post is not None else None
    return {'goal_sheet_id': gs.goal_sheet_id, 'emp_code': gs.emp_code, 'full_name': e.full_name,
            'designation': d.name_en if d else e.designation_code, 'category': d.employee_category if d else None,
            'status': gs.status, 'self_missing': gs.self_missing == 'Y', 'late_entry': late,
            'pre_norm_score': s6(gs.pre_norm_score), 'pre_norm_level': gs.pre_norm_level, 'own_pct': s4(own), 'pct': s4(pct),
            'post_score': s6(post), 'post_level': level, 'changed': level is not None and level != gs.pre_norm_level}


def _rows(db: Session, c: AppraisalCycle, pcts: dict) -> list[dict]:
    has_pool = P.pool_record(db, c) is not None
    return [_member(db, gs, e, *pcts[gs.emp_code], has_pool and gs.status == 'Pre-Normalized')
            for gs, e in P.split(db, c)['members']]


def _dist(members: list[dict], guideline: list[dict], published: bool) -> list[dict]:
    before = calc.distribution([m['pre_norm_level'] for m in members], guideline)
    after = calc.distribution([m['post_level'] or m['pre_norm_level'] for m in members], guideline)
    return [{**{k: (s6(v) if isinstance(v, Decimal) else v) for k, v in b.items()},
             'post_count': a['count'], 'post_share': s6(a['share']), 'post_deviation': s6(a['deviation']),
             'post_warn': a['warn'], 'alert': a['warn'] and not published} for b, a in zip(before, after, strict=True)]


def _off(dist: list[dict]) -> list[str]:
    """Levels whose Final (Post Norm) is off the guideline (BR-27.1, decision 0036 B1)."""
    return [r['level_code'] for r in dist if r['post_warn']]


def _short(rows) -> list[dict]:
    return [{'goal_sheet_id': gs.goal_sheet_id, 'emp_code': gs.emp_code, 'full_name': e.full_name, 'status': gs.status}
            for gs, e in rows]


def board(db: Session, c: AppraisalCycle, allowed: list[str], ask: dict) -> dict:
    """`ask` = the numbers of the confirm box of Publish (publish.ask, CR-033)."""
    n = numbers(db, c)
    rows = _rows(db, c, _pcts(db, c))
    rec, parts = P.pool_record(db, c), P.split(db, c)
    s = n['suggested']
    return {'cycle_id': c.id, 'revision': P.revision(db, c),
            'cycle_code': c.cycle_code, 'org_code': c.org_code, 'org_name': db.get(OrgUnit, c.org_code).org_name,
            'year': c.appraisal_year, 'cycle_status': c.status, 'people': len(rows),
            'ideal_mean': s6(n['ideal']), 'pool_mean': s6(n['mean']), 'gap': s6(n['gap']),
            'suggested_pct': s4(s), 'suggested_code': calc.level_code_of(s) if s is not None else None,
            'min_pool_size': n['min'],
            'pool_level': ({'level_code': rec.level_code, 'pct': s4(settings.level(db, rec.level_code).pct), 'reason': rec.reason,
                            'round_no': rec.round_no, 'status': rec.status} if rec else None),
            'recommended': len(rows) if s else 0,
            'normalized_for': sum(1 for m in rows if m['pct'] is not None and Decimal(m['pct']) != 0),
            'distribution': _dist(rows, n['guideline'], c.status in snapshot.PUBLISHED), 'members': rows,
            'waiting': _short(parts['waiting']), 'missing': _short(parts['missing']),
            'allowed_actions': allowed, 'publish_info': ask}


def preview(db: Session, c: AppraisalCycle, try_pool: str | None, try_people: dict | None) -> dict:
    n, published = numbers(db, c), c.status in snapshot.PUBLISHED
    rows = _rows(db, c, _pcts(db, c, try_pool, try_people))
    dist = _dist(rows, n['guideline'], published)
    now = _dist(_rows(db, c, _pcts(db, c)), n['guideline'], published)
    return {'distribution': dist, 'members': rows, 'changed_count': sum(1 for m in rows if m['changed']),
            'people': len(rows), 'off_before': _off(now), 'off_after': _off(dist)}
