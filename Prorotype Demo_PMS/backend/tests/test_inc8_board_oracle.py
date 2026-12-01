"""INC-8 test oracle on the real pools of scenario S-YELATE2026 (16/12/2026), through the API of brief INC-08 "INC-8"
(AC-n2, AC-n3, AC-n4; BR-19.2, BR-22.1, BR-23.1, BR-23.2, BR-24.1, BR-24.2, BR-25.1, BR-26.1, BR-26.2, BR-28.1, BR-32.4;
TS-13.1, TS-14.1, TS-15.1). Written BEFORE the code (plan mục 9), so the module is xfail(strict) until phase 2; phase 2
removes the mark.

Why not the numbers of sheet Calibration_Pool: the TS of INC-7 leave a few people different from the sheet (EMP-027,
EMP-074 at 5B in TS-18.1; EMP-059 has no L1 rating, TS-32.1, so she is not in pool C04). EMP-023 self-rated on 20/10
(S-YE2026L1), so she keeps 5.0 as in the sheet.
Review G4.7b proposed: the sheet stays the golden of the formulas (test_inc8_norm_oracle.py); the golden of the board is
the real pool of the scenario. GOLDEN below was computed on 01/12/2026 by running S-YELATE2026 and reading
goal_sheet.pre_norm_score of every Pre-Normalized goal sheet of an Active employee (brief INC-08 mục Dữ liệu, bảng golden),
then mean, gap and suggested level by hand-checked Decimal (ideal 5.5, minimum 5 people)."""
import datetime as dt
from decimal import Decimal

import pytest
from inc5_helpers import CAHR_C01, CHR_004, L1_020, go
from inc7a_helpers import GS_022, login

from app.scenarios.inc7b_yearend import ye_late_2026

pytestmark = pytest.mark.xfail(reason='INC-8 pha 2 chưa code API /pools', strict=True)

D = Decimal
REASON = 'Pool đánh giá cao hơn bell curve chuẩn'

# pool: (people, pool mean 6 digits, gap 6 digits, suggested pct, members). C01 = sheet minus EMP-027 (10 → 7.3, 5B self)
# and EMP-074 (7.4 → 6.684, 5B self): 125.042 ÷ 19; C04 = sheet minus EMP-059 (no L1 rating): 18.5 ÷ 5, exactly the minimum
# of 5 people so it still has a suggestion (BR-25.2: only fewer than the minimum has none). C02, C03, C05 = the sheet.
GOLDEN: dict[str, tuple[int, str, str, str, set[str]]] = {
    'C01': (19, '6.581158', '-0.164281', '-0.15', {*(f'EMP-{n:03d}' for n in range(19, 36)), 'EMP-074', 'EMP-075'}),
    'C02': (6, '5.600000', '-0.017857', '0', {'EMP-037', 'EMP-038', 'EMP-039', 'EMP-040', 'EMP-041', 'EMP-076'}),
    'C03': (6, '5.666667', '-0.029412', '-0.05', {'EMP-046', 'EMP-047', 'EMP-048', 'EMP-049', 'EMP-050', 'EMP-077'}),
    'C04': (5, '3.700000', '0.486486', '0.15', {'EMP-056', 'EMP-057', 'EMP-058', 'EMP-060', 'EMP-078'}),
    'C05': (6, '5.116667', '0.074919', '0.05', {'EMP-065', 'EMP-066', 'EMP-067', 'EMP-068', 'EMP-069', 'EMP-079'}),
}


@pytest.fixture
def late(db):
    """S-YELATE2026: every L1 submitted except C04 EMP-059 (YE Manager-Missing on 16/12)."""
    ye_late_2026(db)
    go(db, dt.date(2026, 12, 16))
    return db


def pools(client, h) -> dict[str, dict]:
    r = client.get('/api/pools', params={'year': 2026}, headers=h)
    assert r.status_code == 200, r.text
    return {p['org_code']: p for p in r.json()}


def board(client, h, org: str) -> dict:
    r = client.get(f'/api/pools/{pools(client, h)[org]["cycle_id"]}/board', headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def member(b: dict, emp: str) -> dict:
    return next(m for m in b['members'] if m['emp_code'] == emp)


def apply_pool(client, h, org: str, level: str, reason: str | None = REASON):
    cid = pools(client, h)[org]['cycle_id']
    return client.post(f'/api/pools/{cid}/level', json={'level_code': level, 'reason': reason}, headers=h)


def apply_person(client, h, gs_id: str, level: str, reason: str | None = 'Giữ điểm theo minh chứng riêng'):
    return client.post(f'/api/goal-sheets/{gs_id}/norm-level', json={'level_code': level, 'reason': reason}, headers=h)


@pytest.mark.br('BR-25.1', 'BR-26.1', 'BR-26.2', 'BR-19.2')
@pytest.mark.ts('TS-13.1')
@pytest.mark.req('PM-30', 'PM-32')
def test_board_numbers_of_the_five_real_pools(client, late):
    h = login(client, CHR_004)
    for org, (people, mean, gap, pct, members) in GOLDEN.items():
        b = board(client, h, org)
        assert b['people'] == people, org
        assert D(b['ideal_mean']) == D('5.5'), org
        assert D(b['pool_mean']) == D(mean), org
        assert D(b['gap']) == D(gap), org
        assert D(b['suggested_pct']) == D(pct), org
        assert {m['emp_code'] for m in b['members']} == members, org
        assert b['recommended'] == (people if D(pct) != 0 else 0), org
        assert b['normalized_for'] == 0 and b['pool_level'] is None, org
        assert all(m['status'] == 'Pre-Normalized' and m['post_score'] is None for m in b['members']), org
    c04 = board(client, h, 'C04')
    assert 'EMP-059' not in {m['emp_code'] for m in c04['members']}
    assert [m['emp_code'] for m in c04['missing']] == ['EMP-059']
    assert c04['waiting'] == []


@pytest.mark.br('BR-28.1')
@pytest.mark.ts('TS-13.1')
def test_preview_shows_post_norm_and_saves_nothing(client, late):
    h = login(client, CHR_004)
    cid = pools(client, h)['C01']['cycle_id']
    r = client.post(f'/api/pools/{cid}/preview', json={'level_code': 'NL-M15'}, headers=h)
    assert r.status_code == 200, r.text
    p = member(r.json(), 'EMP-022')
    assert (D(p['post_score']), p['post_level']) == (D('6.5943'), '2B')
    b = board(client, h, 'C01')
    assert b['pool_level'] is None
    assert member(b, 'EMP-022')['status'] == 'Pre-Normalized' and member(b, 'EMP-022')['post_score'] is None


@pytest.mark.br('BR-22.1', 'BR-23.1', 'BR-23.2', 'BR-24.2', 'BR-32.4')
@pytest.mark.ts('TS-14.1')
@pytest.mark.req('PM-33', 'TR-normalization_record.choose_level>draft', 'TR-normalization_record.recalculate_rating_score>applied',
                 'TR-normalization_record.redo>draft', 'TR-goal_sheet.recalculate_rating_score>normalized')
def test_c01_apply_redo_and_person_override_from_the_score_before(client, late):
    """C01 −15% → EMP-022 7.758 × 0.85 = 6.5943 (2B); −5% then −10% → 6.9822 (2B), never stacked; EMP-022 own 0% → 7.758
    (2A) and stays 0% when the pool is applied again; no reason → 409 BR-24.2."""
    h = login(client, CHR_004)
    r = apply_pool(client, h, 'C01', 'NL-M15')
    assert r.status_code == 200, r.text
    b = r.json()
    assert (b['pool_level']['level_code'], b['pool_level']['round_no'], b['pool_level']['status']) == ('NL-M15', 1, 'Applied')
    m = member(b, 'EMP-022')
    assert (m['status'], D(m['pct']), D(m['post_score']), m['post_level'], m['changed']) == ('Normalized', D('-0.15'), D('6.5943'), '2B', True)
    assert all(m['status'] == 'Normalized' for m in b['members'])
    assert b['normalized_for'] == b['people']

    for level, score in (('NL-M05', '7.3701'), ('NL-M10', '6.9822')):
        r = apply_pool(client, h, 'C01', level, 'Vòng sau: đổi mức theo thảo luận')
        assert r.status_code == 200, r.text
        assert D(member(r.json(), 'EMP-022')['post_score']) == D(score)
    assert r.json()['pool_level']['round_no'] == 3

    r = apply_person(client, h, GS_022, 'NL-000')
    assert r.status_code == 200, r.text
    m = member(r.json(), 'EMP-022')
    assert (D(m['own_pct']), D(m['post_score']), m['post_level'], m['changed']) == (D(0), D('7.758'), '2A', False)
    m = member(apply_pool(client, h, 'C01', 'NL-M15', 'Áp lại mức pool').json(), 'EMP-022')
    assert (D(m['pct']), m['post_level']) == (D(0), '2A')                 # BR-23.2: the person's level wins

    for bad in (apply_pool(client, h, 'C01', 'NL-M10', None), apply_pool(client, h, 'C01', 'NL-M10', '  '),
                apply_person(client, h, GS_022, 'NL-M05', None)):
        assert bad.status_code == 409 and 'BR-24.2' in bad.text
    assert apply_pool(client, h, 'C01', 'NL-M20').status_code in (409, 422)   # not in the catalog (BR-23.1)


@pytest.mark.br('BR-24.1')
@pytest.mark.req('PM-32', 'PM-33')
def test_only_corporate_hr_sees_and_normalizes(client, late):
    """Menu 4 is Corporate HR only (MN-4, BR-36.3, VIS-7): the pool list already carries suggested / applied levels, so
    Campus HR and the L1 get 403 on every /pools call; the cycle id is read by Corporate HR (review G4.8 lượt 0 F2)."""
    h_chr, h_cahr, h_l1 = login(client, CHR_004), login(client, CAHR_C01), login(client, L1_020)
    cid = pools(client, h_chr)['C01']['cycle_id']
    for h in (h_cahr, h_l1):
        assert client.get('/api/pools', params={'year': 2026}, headers=h).status_code == 403
        assert client.get(f'/api/pools/{cid}/board', headers=h).status_code == 403
        assert client.post(f'/api/pools/{cid}/preview', json={'level_code': 'NL-M15'}, headers=h).status_code == 403
        r = client.post(f'/api/pools/{cid}/level', json={'level_code': 'NL-M15', 'reason': REASON}, headers=h)
        assert r.status_code == 403
        assert apply_person(client, h, GS_022, 'NL-000').status_code == 403


@pytest.mark.br('BR-23.1')
@pytest.mark.ts('TS-15.1')
def test_c02_no_change_still_writes_a_record(client, late):
    h = login(client, CHR_004)
    r = apply_pool(client, h, 'C02', 'NL-000', 'Pool gần bell curve chuẩn')
    assert r.status_code == 200, r.text
    b = r.json()
    assert b['pool_level']['level_code'] == 'NL-000' and D(b['pool_level']['pct']) == 0
    for m in b['members']:
        assert m['status'] == 'Normalized'
        assert D(m['post_score']) == D(m['pre_norm_score']) and m['post_level'] == m['pre_norm_level']
    assert b['normalized_for'] == 0
    rec = client.get(f'/api/pools/{b["cycle_id"]}/records', headers=h)
    assert rec.status_code == 200 and rec.json()[0]['level_code'] == 'NL-000'
