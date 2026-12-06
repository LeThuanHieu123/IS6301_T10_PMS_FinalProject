"""CR-030 E2E (decision 0033 B3, C4, D1): the button Lưu of the KPI drawer, at Year-End (the L1 EMP-020 on GS-2026-022, the case
of the BA lead's picture) and at Mid-Year (the employee EMP-022). Cause found: the select Mức was left uncontrolled on a KPI
without a level, so after Trước / Sau it kept showing the level picked on the KPI before while the draft was empty: Lưu
was off and Sau saved nothing. Now:
- Lưu is never off; with nothing to save it does nothing (C4);
- a KPI without a level shows its own suggested level (D1); only Lưu saves it, Trước / Sau without a change do not;
- a change (here another level) is saved by Sau as before; a KPI with no number shows "Chọn mức", never another KPI's level.
Three KPI at the end of the sheet: A (number, no level), B (number, no level), C (no number, no level)."""
import re

import pytest
from conftest import token
from playwright.sync_api import Page, expect
from test_inc6_midyear import call, draft, open_kpi, pick_level, scenario
from test_inc7_l1_yearend import GS, draft_l1

A, B, C = 'VB-02', 'VB-03', 'VB-04'


def _block(phase: str, emp: str) -> dict:
    return call('GET', f'/api/goal-sheets/{GS}/{phase}', token(emp))


def _kpi(b: dict, code: str) -> dict:
    return next(p for k in b['kras'] for p in k['kpis'] if p['kpi_code'] == code)


def _level(phase: str, emp: str, key: str, code: str) -> str | None:
    return (_kpi(_block(phase, emp), code)[key] or {}).get('level')


def _prepare(phase: str, emp: str, side: str, key: str) -> dict[str, str]:
    """A and B keep a number without a level, C has neither; returns the suggested level of A and B."""
    tok, path = token(emp), 'self' if side == 'Employee' else 'l1'
    b = _block(phase, emp)
    value = {code: (_kpi(b, code)[key] or {}).get('achievement') or _kpi(b, code)['target'] for code in (A, B)}
    lines = [{'kpi_code': code, 'achievement': value[code], 'level': None, 'note': None} for code in (A, B)]
    lines.append({'kpi_code': C, 'achievement': None, 'level': None, 'note': None})
    call('PUT', f'/api/goal-sheets/{GS}/{phase}/{path}', tok, {'revision': b['revision'], 'lines': lines})
    return {code: call('POST', f'/api/goal-sheets/{GS}/{phase}/suggest', tok,
                       {'side': side, 'kpi_code': code, 'achievement': value[code]})['suggested'] for code in (A, B)}


def _walk(page: Page, phase: str, emp: str, key: str, hint: dict[str, str]) -> None:
    d = open_kpi(page, A)
    level = d.get_by_role('combobox', name='Mức')
    save = d.get_by_role('button', name='Lưu', exact=True)
    expect(level).to_have_text(re.compile(f'^{hint[A]} ·'))                         # the suggestion, shown (D1)
    expect(save).to_be_enabled()                                                     # never off (B3)
    d.get_by_role('button', name='Sau').click()                                      # no change: nothing saved (D1)
    expect(d).to_contain_text(B)
    assert _level(phase, emp, key, A) is None
    expect(level).to_have_text(re.compile(f'^{hint[B]} ·'))                         # its own suggestion, not A's
    other = next(x for x in _kpi(_block(phase, emp), B)['levels'] if x != hint[B])
    pick_level(page, d, other)
    d.get_by_role('button', name='Sau').click()                                      # a change: Sau saves it first
    expect(page.get_by_text(f'Đã lưu nháp {B}')).to_be_visible()
    expect(d).to_contain_text(C)
    assert _level(phase, emp, key, B) == other
    expect(level).to_have_text('Chọn mức')                                           # no number, no suggestion: never B's level
    expect(save).to_be_enabled()
    rev = _block(phase, emp)['revision']
    save.click()                                                                     # nothing to save: nothing happens (C4)
    page.wait_for_timeout(500)
    expect(page.get_by_text(f'Đã lưu nháp {C}')).to_have_count(0)
    assert _block(phase, emp)['revision'] == rev and _level(phase, emp, key, C) is None
    d.get_by_role('button', name='Trước').click()
    d.get_by_role('button', name='Trước').click()
    expect(d).to_contain_text(A)
    expect(level).to_have_text(re.compile(f'^{hint[A]} ·'))
    done = _block(phase, emp)['counts'][key]
    save.click()                                                                     # Lưu saves the suggestion: the KPI is rated
    expect(page.get_by_text(f'Đã lưu nháp {A}')).to_be_visible()
    assert _level(phase, emp, key, A) == hint[A]
    assert _block(phase, emp)['counts'][key] == done + 1


@pytest.mark.ts('TS-10.2')
def test_year_end_l1_lưu_saves_the_suggested_level_and_sau_alone_does_not(page: Page, login):
    scenario('S-YE2026L1')                                       # 05/11/2026: EMP-022 self-rated, the L1 box prefilled (BR-18.2)
    draft_l1(skip='')
    hint = _prepare('year-end', 'EMP-020', 'L1', 'l1')
    login('EMP-020', f'/team-review/{GS}')
    _walk(page, 'year-end', 'EMP-020', 'l1', hint)


# the Mid-Year side of the same fix; TS-36.1 belongs to INC-6, so its marker stays in the INC-6 files
def test_mid_year_self_lưu_saves_the_suggested_level_and_sau_alone_does_not(page: Page, login):
    scenario('S-MY2026')                                         # 01/07/2026: EMP-022 has not self-rated yet
    draft(GS, 'EMP-022', 'Employee')
    hint = _prepare('mid-year', 'EMP-022', 'Employee', 'self')
    login('EMP-022', '/my-review')
    _walk(page, 'mid-year', 'EMP-022', 'self', hint)
