"""INC-6 CR-025: what the Mid-Year block gives the new screens: the description of each KPI (drawer, CR-025 mục F.4) and the
numbers of comments by KPI (BR-16.5: a reply counts, a reaction does not)."""
import datetime as dt

import pytest
from inc6_helpers import EMP_039, L1_037, block, comment, kpis, login, open_mid_year, react, reply
from sqlalchemy import select

from app.data.library_tables import Kpi

GS = 'GS-2026-039'


def test_the_block_carries_the_description_of_every_kpi(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    b = block(client, login(client, EMP_039), GS)
    mine = kpis(b)
    assert mine, 'EMP-039 has KPI'
    library = {k.kpi_code: k.description for k in db.scalars(select(Kpi).where(Kpi.kpi_code.in_(mine)))}
    assert {code: p['description'] for code, p in mine.items()} == library and all(library.values())


@pytest.mark.br('BR-16.5', 'BR-16.6')
@pytest.mark.req('VIS-1')
def test_comment_numbers_by_kpi_count_replies_and_never_reactions(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    emp, l1 = login(client, EMP_039), login(client, L1_037)
    root = kpis(comment(client, l1, GS, 'Về ACA-01.', 'ACA-01').json())['ACA-01']['comments'][-1]['id']
    comment(client, l1, GS, 'Chung.')
    reply(client, emp, GS, root, 'Dạ.')
    reply(client, l1, GS, root, 'Vâng.')
    react(client, emp, root, 'like')
    b = block(client, emp, GS)
    assert b['counts']['comments'] == 4 and b['counts']['general'] == 1
    assert kpis(b)['ACA-01']['comment_count'] == 3 and sum(p['comment_count'] for p in kpis(b).values()) == 3
