"""CR-022 at 2.2 (decision 0024 B1, B2): Corporate HR has no cycle selector (the bản gốc has no cycle, BR-40.6) and sees each
campus in the cycle it works on; Campus HR keeps the selector, which shows the cycle name."""
import pytest
from inc4_helpers import CAHR_C02, CHR_007, campus_2026

from tests.conftest import login


@pytest.mark.req('BR-40.6')
def test_corporate_hr_has_no_cycle_selector_campus_hr_sees_names(client, db):
    campus_2026(db)
    corp = client.get('/api/templates', headers=login(client, CHR_007)).json()
    assert corp['cycles'] == [] and corp['cycle'] is None and corp['waiting'] == []
    one = client.get('/api/templates/TPL-TCH', headers=login(client, CHR_007)).json()
    assert one['cycle'] is None and {c['org_code']: c['cycle_code'] for c in one['campuses']} == {f'C0{i}': 'CYC-2026' for i in range(1, 6)}
    hr = client.get('/api/templates', headers=login(client, CAHR_C02)).json()
    assert hr['cycle'] == 'CYC-2026' and hr['cycles'][0] == {'code': 'CYC-2026', 'name': 'Appraisal Year 2026'}
