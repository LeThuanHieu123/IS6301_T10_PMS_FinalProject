"""CR-028 vòng 2 (decision 0031 E3, docx / xlsx bản 24): the sheet KRA has a 4th column "Mô tả" (Data_Dictionary
KRA | description, Text(1000), not required). The seed loads it for the 9 KRA, so the frame KRA of the rating drawer shows a
real description instead of "—"."""
import datetime as dt

from inc6_helpers import EMP_039, block, login, open_mid_year
from sqlalchemy import select

from app.data.library_tables import Kra
from app.data.seed.loader import rows

GS = 'GS-2026-039'


def test_every_kra_of_the_library_has_the_description_of_the_sheet(db):
    sheet = {c[0]: c[3] for c in rows('KRA', r'KRA-\d\d')}
    assert len(sheet) == 9 and all(v.strip() for v in sheet.values())               # bản 24: all 9 KRA have one
    seeded = dict(db.execute(select(Kra.kra_code, Kra.description)).all())
    assert seeded == sheet
    assert seeded['KRA-01'].startswith('Chất lượng giảng dạy trên lớp')


def test_the_mid_year_block_sends_the_seeded_description_of_each_kra(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    kras = block(client, login(client, EMP_039), GS)['kras']
    assert kras
    for k in kras:
        assert k['kra_description'] == db.get(Kra, k['kra_code']).description and k['kra_description']
