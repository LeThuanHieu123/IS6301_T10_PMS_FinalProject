"""CR-023 (decision 0024 B6, B7): 16 new designations with no sample employee; the leadership designations (Principal, Vice
Principal; Director, Vice Director) are PMS eligible = N; EMP-002 (Director, Academics) has nobody to rate any more."""
import pytest
from sqlalchemy import func, select

from app.data.org_tables import Designation, Employee
from tests.conftest import login
from tests.inc1_helpers import USERS

NEW_Y = {'DES-HOD': 'TPL-COOR', 'DES-ECA': 'TPL-COOR', 'DES-SEN': 'TPL-TCH', 'DES-LIB': 'TPL-NAS', 'DES-CSL': 'TPL-NAS', 'DES-EXO': 'TPL-NAS',
         'DES-LAB': 'TPL-NAS', 'DES-REC': 'TPL-NAS', 'DES-PUR': 'TPL-NAS', 'DES-TRN': 'TPL-NAS', 'DES-SECM': 'TPL-NAS', 'DES-PRE': 'TPL-ADM',
         'DES-ITM': 'TPL-NAM', 'DES-FINM': 'TPL-NAM'}
LEADERS = ('DES-PRIN', 'DES-VP', 'DES-DACA', 'DES-HRD', 'DES-DOPS', 'DES-DMKT')


@pytest.mark.req('DR-52@INC-1', 'DR-39')
def test_forty_designations_leaders_not_eligible(db):
    des = {d.designation_code: d for d in db.scalars(select(Designation))}
    assert len(des) == 40 and set(NEW_Y) | {'DES-DOPS', 'DES-DMKT'} <= set(des)
    assert {des[c].pms_eligible for c in LEADERS} == {'N'} and {des[c].pms_eligible for c in NEW_Y} == {'Y'}
    assert (des['DES-HOD'].employee_category, des['DES-LIB'].employee_category, des['DES-DOPS'].employee_category) == \
        ('Academic', 'Non-Academic', 'Non-Academic')
    new = set(NEW_Y) | {'DES-DOPS', 'DES-DMKT'}
    assert db.scalar(select(func.count()).select_from(Employee).where(Employee.designation_code.in_(new))) == 0   # 0 sample employee


@pytest.mark.req('DR-52@INC-1', 'DR-32')
def test_director_academics_keeps_his_account_without_a_role(client):
    """His 5 Principals are not appraised, so the system gives him no L1 role (design 04 §3): 1.1 and the 7.1 overview only."""
    me = client.get('/api/auth/me', headers=login(client, USERS['DIR_HQ'])).json()
    assert me['roles'] == [] and [m['id'] for m in me['menu']] == ['MN-1.1', 'MN-7.1']


@pytest.mark.req('DR-52@INC-1')
def test_new_designations_are_listed_in_their_template(client):
    rows = {r['template_code']: r for r in client.get('/api/templates', headers=login(client, USERS['CHR'])).json()['rows']}
    assert 'TPL-LDR' not in rows
    for code, tpl in NEW_Y.items():
        assert code in rows[tpl]['designation_codes'], code
    assert not {d for r in rows.values() for d in r['designation_codes']} & set(LEADERS)
