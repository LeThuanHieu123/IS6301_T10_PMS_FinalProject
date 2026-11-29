"""P3: spec loading rules (design 04 §5) and golden dates (plan 3.4, design 04 §7-§8)."""
import datetime as dt

import pytest
import yaml

from app.core import dates
from app.core.config import settings
from app.core.spec import SpecError, get_spec, parse_cell

D = dt.date


def test_every_permission_cell_parses():
    raw = yaml.safe_load((settings.spec_dir / 'permissions.yaml').read_text(encoding='utf-8'))['rows']
    role_cells = sum(1 for r in raw for k in ('CHR', 'CAHR', 'L1', 'EMP') if r.get(k))
    sys_cells = sum(1 for r in raw if r.get('SYS') is not None)
    spec = get_spec()
    parsed_roles = sum(len(row.grants) for row in spec.permissions.values())
    parsed_sys = sum(1 for row in spec.permissions.values() if row.system)
    assert (parsed_roles, parsed_sys) == (role_cells, sys_cells)
    # v9.3: 100 cells; v9.5 (CR-004): PM-16 CHR, PM-28 EMP, PM-29 EMP, PM-42, PM-43, PM-44 added 9; v14 (CR-010): PM-03 CAHR;
    # v21 (CR-024): PM-38 CAHR, L1, EMP read 8.4
    assert parsed_roles + parsed_sys == 113


def test_bad_cell_is_refused():
    with pytest.raises(SpecError):
        parse_cell('Xem tất cả', 'PM-99.CHR')
    g = parse_cell('CU/team (tới khi Submit)', 'PM-21.L1')
    assert g.rights == frozenset('CU') and g.scope == 'team' and g.condition == '(tới khi Submit)'


def test_menu_union_of_roles():
    spec = get_spec()
    assert [m['id'] for m in spec.menu_for({'EMP'})] == ['MN-1.1', 'MN-3', 'MN-6', 'MN-7.1', 'MN-7.2', 'MN-8.4']   # 8.4 read only (CR-024)


@pytest.mark.parametrize('start, n, expected', [
    (D(2026, 10, 31), 5, D(2026, 11, 6)),      # BR-34.1: 31/10 is a Saturday, max extension 06/11
    (D(2026, 10, 30), 1, D(2026, 11, 2)),
])
def test_working_days(start, n, expected):
    assert dates.add_working_days(start, n) == expected


def test_golden_lock_and_resubmit_dates():
    my_start = D(2026, 6, 1)
    assert dates.goal_lock_date(my_start, 30) == D(2026, 5, 2)
    assert dates.last_reapply_day(my_start, 30) == D(2026, 5, 1)
    deadline = D(2026, 2, 28)
    assert dates.resubmit_due(deadline, D(2026, 2, 10), 7) == D(2026, 2, 28)
    assert dates.resubmit_due(deadline, D(2026, 3, 15), 7) == D(2026, 3, 22)
    assert dates.resubmit_due(deadline, D(2026, 4, 20), 7) == D(2026, 4, 27)
    assert dates.resubmit_due(deadline, D(2026, 5, 1), 7) == D(2026, 5, 8)


def test_until_end_of_day_convention():
    assert dates.day_after(D(2026, 7, 31)) == D(2026, 8, 1)      # Mid-Year closes on 01/08 (BR-43.3)
    assert dates.day_after(D(2026, 12, 15)) == D(2026, 12, 16)   # L1 max date locks on 16/12 (BR-44.3)
    assert dates.parse_vn('15/12/2026') == D(2026, 12, 15)
