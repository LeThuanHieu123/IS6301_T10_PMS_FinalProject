"""INC-6 CR-026: file on a comment or a reply (BR-16.7, files by BR-46.3): TS-09.4. At most 5 files of 5 MB, PDF / Word /
Excel / PowerPoint / JPG / PNG; one wrong file and nothing is saved (422, the file and the reason); a comment needs words or a
file; whoever sees the comment downloads its files (others get 404); the files of a comment are not the files of a KPI."""
import datetime as dt

import pytest
from inc6_helpers import (
    CAHR_C01,
    CAHR_C02,
    CHR_004,
    EMP_039,
    L1_037,
    block,
    comment,
    download_file,
    find_comment,
    go,
    kpis,
    login,
    open_mid_year,
    reply,
    upload,
)
from sqlalchemy import func, select

from app.data.feedback_tables import CommentAttachment, Feedback, KpiAttachment

GS = 'GS-2026-039'
PNG = b'\x89PNG\r\n\x1a\n' + b'\x00' * 24
PDF = b'%PDF-1.4 bien ban du gio'
MB5 = 5 * 1024 * 1024


def _counts(db) -> tuple[int, int]:
    """Comments of the sheet and files of comments, to prove that a refused call saved nothing."""
    return (db.scalar(select(func.count()).select_from(Feedback).where(Feedback.goal_sheet_id == GS, Feedback.phase == 'MY')),
            db.scalar(select(func.count()).select_from(CommentAttachment)))


def _root(r) -> dict:
    """The newest comment of ACA-01 in the block that call returned."""
    assert r.status_code == 200, r.text
    return kpis(r.json())['ACA-01']['comments'][-1]


def _day(db) -> None:
    open_mid_year(db, dt.date(2026, 6, 10))


@pytest.mark.ts('TS-09.4')
@pytest.mark.br('BR-16.7', 'BR-46.3')
@pytest.mark.req('PM-20', 'VIS-1')
def test_ts09_4_a_comment_with_a_png_and_a_pdf_is_seen_and_downloaded_by_everyone_who_sees_it(client, db):
    _day(db)
    emp, l1, hr, chr_ = login(client, EMP_039), login(client, L1_037), login(client, CAHR_C02), login(client, CHR_004)
    r = comment(client, emp, GS, 'Em gửi ảnh buổi dự giờ và biên bản.', 'ACA-01', files=[('buoi_du_gio.png', PNG), ('bien_ban.pdf', PDF)])
    assert r.status_code == 200, r.text
    got = kpis(r.json())['ACA-01']['comments'][0]
    assert [(a['file_name'], a['mime_type'], a['size_bytes'], a['is_image']) for a in got['attachments']] == [
        ('buoi_du_gio.png', 'image/png', len(PNG), True), ('bien_ban.pdf', 'application/pdf', len(PDF), False)]
    png_id, pdf_id = (a['id'] for a in got['attachments'])
    for h in (emp, l1, hr, chr_):                                                      # PM-17 readers: VIS-1
        img = download_file(client, h, png_id)
        assert (img.status_code, img.headers['content-type'], img.content) == (200, 'image/png', PNG)
        assert 'inline' in img.headers['content-disposition']                        # a picture can show in the comment
        doc = download_file(client, h, pdf_id)
        assert (doc.status_code, doc.headers['content-type'], doc.content) == (200, 'application/pdf', PDF)
        assert 'attachment' in doc.headers['content-disposition'] and 'bien_ban.pdf' in doc.headers['content-disposition']
    assert find_comment(block(client, l1, GS), got['id'])['attachments'] == got['attachments']       # the same for every reader
    assert kpis(block(client, emp, GS))['ACA-01']['self']['files'] == []              # not a file of the KPI (BR-16.7)


@pytest.mark.ts('TS-09.4')
@pytest.mark.br('BR-16.7', 'BR-46.3')
def test_a_reply_carries_files_too_and_five_files_pass(client, db):
    _day(db)
    emp, l1 = login(client, EMP_039), login(client, L1_037)
    root = _root(comment(client, l1, GS, 'Gốc.', 'ACA-01'))
    five = [(f'anh_{i}.png', PNG) for i in range(4)] + [('exact_5mb.pdf', b'%PDF' + b'x' * (MB5 - 4))]
    r = reply(client, emp, GS, root['id'], 'Dạ em gửi 5 file.', files=five)
    assert r.status_code == 200, r.text
    mine = find_comment(r.json(), root['id'])['replies'][0]
    assert [a['file_name'] for a in mine['attachments']] == [n for n, _ in five]        # in the order sent
    assert mine['attachments'][-1]['size_bytes'] == MB5                                 # 5 MB exactly is fine
    only_file = reply(client, emp, GS, mine['id'], '', files=[('chi_co_file.pdf', PDF)])  # no words, one file
    assert only_file.status_code == 200, only_file.text
    leaf = find_comment(only_file.json(), mine['id'])['replies'][0]
    assert (leaf['content'], leaf['depth'], [a['file_name'] for a in leaf['attachments']]) == ('', 2, ['chi_co_file.pdf'])


@pytest.mark.ts('TS-09.4')
@pytest.mark.br('BR-16.7', 'BR-46.3')
def test_a_wrong_file_blocks_the_whole_comment_with_the_file_and_the_reason(client, db):
    _day(db)
    emp = login(client, EMP_039)
    before = _counts(db)
    six = [(f'f{i}.pdf', PDF) for i in range(1, 7)]
    r = comment(client, emp, GS, 'Sáu file.', 'ACA-01', files=six)
    assert r.status_code == 422 and r.json()['code'] == 'BR-16.7'
    assert 'f6.pdf' in r.json()['message'] and 'tối đa 5 file' in r.json()['message']        # the sixth file, the limit
    big = comment(client, emp, GS, 'Quá nặng.', 'ACA-01', files=[('ok.pdf', PDF), ('nang.pdf', b'x' * (MB5 + 1))])
    assert big.status_code == 422 and 'nang.pdf' in big.json()['message'] and 'quá 5 MB' in big.json()['message']
    assert 'ok.pdf' not in big.json()['message']                                             # only the wrong file is named
    zipped = comment(client, emp, GS, 'Nén.', 'ACA-01', files=[('ho_so.zip', b'PK\x03\x04 zip')])
    assert zipped.status_code == 422 and 'ho_so.zip' in zipped.json()['message'] and 'PDF, Word, Excel' in zipped.json()['message']
    assert 'ho_so.zip' in zipped.json()['fields']['files']                                   # the form shows it under the files
    empty = comment(client, emp, GS, 'Rỗng.', 'ACA-01', files=[('rong.pdf', b'')])
    assert empty.status_code == 422 and 'rong.pdf' in empty.json()['message'] and 'rỗng' in empty.json()['message']
    mixed = comment(client, emp, GS, 'Lẫn.', 'ACA-01', files=[('tot.png', PNG), ('xau.exe', b'MZ')])
    assert mixed.status_code == 422 and 'xau.exe' in mixed.json()['message']
    assert _counts(db) == before                                                              # nothing was saved: no comment, no file
    root = _root(comment(client, login(client, L1_037), GS, 'Gốc.', 'ACA-01'))
    before = _counts(db)
    assert reply(client, emp, GS, root['id'], 'Trả lời.', files=[('x.zip', b'PK')]).status_code == 422
    assert _counts(db) == before


@pytest.mark.br('BR-16.7')
def test_a_comment_needs_words_or_a_file_and_words_stay_within_1000(client, db):
    _day(db)
    emp = login(client, EMP_039)
    before = _counts(db)
    for words in ('', '   ', '\n'):
        r = comment(client, emp, GS, words, 'ACA-01')
        assert r.status_code == 409 and r.json()['code'] == 'VALIDATION', r.text
    assert comment(client, emp, GS, 'x' * 1001, 'ACA-01', files=[('a.pdf', PDF)]).status_code == 409
    assert _counts(db) == before
    ok = comment(client, emp, GS, '', 'ACA-01', files=[('chi_co_file.pdf', PDF)])              # a file is enough
    assert ok.status_code == 200 and _counts(db) == (before[0] + 1, before[1] + 1)


@pytest.mark.br('BR-16.7', 'BR-16.4')
@pytest.mark.req('PM-20')
def test_after_the_comment_window_no_file_is_taken_and_old_files_are_still_read(client, db):
    _day(db)
    emp, l1 = login(client, EMP_039), login(client, L1_037)
    got = _root(comment(client, emp, GS, 'Có file.', 'ACA-01', files=[('a.pdf', PDF)]))
    go(db, dt.date(2026, 10, 1))
    before = _counts(db)
    late = comment(client, emp, GS, 'Muộn mất rồi.', 'ACA-01', files=[('b.pdf', PDF)])
    assert late.status_code == 409 and late.json()['code'] == 'BR-16.4'                       # from 01/10 read only
    assert reply(client, l1, GS, got['id'], 'Muộn.', files=[('c.pdf', PDF)]).status_code == 409
    assert _counts(db) == before
    assert download_file(client, l1, got['attachments'][0]['id']).content == PDF              # reading stays open


@pytest.mark.br('BR-16.7')
@pytest.mark.req('VIS-1')
def test_who_cannot_see_the_comment_gets_404_on_its_file(client, db):
    _day(db)
    emp = login(client, EMP_039)
    fid = _root(comment(client, emp, GS, 'Có file.', 'ACA-01', files=[('a.png', PNG)]))['attachments'][0]['id']
    stranger = login(client, CAHR_C01)                                                         # Campus HR C01: not the campus of EMP-039
    assert client.get(f'/api/goal-sheets/{GS}/mid-year', headers=stranger).status_code == 403   # he cannot open the goal sheet either
    assert download_file(client, stranger, fid).status_code == 404                            # so the file is not even said to exist
    assert download_file(client, emp, 987654).status_code == 404                              # no such file
    assert client.get(f'/api/comment-attachments/{fid}').status_code == 401                   # not signed in
    assert download_file(client, login(client, CAHR_C02), fid).status_code == 200


@pytest.mark.br('BR-16.7', 'BR-46.3')
def test_files_of_comments_do_not_count_for_the_files_of_a_kpi(client, db):
    _day(db)
    emp = login(client, EMP_039)
    r = comment(client, emp, GS, 'Năm file trên comment.', 'ACA-01', files=[(f'c{i}.pdf', PDF) for i in range(5)])
    assert r.status_code == 200, r.text
    for i in range(5):                                                                        # the KPI still takes its own five (BR-46.3)
        up = upload(client, emp, GS, 'Employee', f'kpi_{i}.pdf', 'ACA-01')
        assert up.status_code == 200, up.text
    assert len(kpis(up.json())['ACA-01']['self']['files']) == 5
    assert upload(client, emp, GS, 'Employee', 'kpi_6.pdf', 'ACA-01').status_code == 409      # the 6th file of the KPI is refused as before
    again = comment(client, emp, GS, 'Và năm file nữa.', 'ACA-01', files=[(f'd{i}.pdf', PDF) for i in range(5)])
    assert again.status_code == 200                                                           # the KPI being full changes nothing here
    assert db.scalar(select(func.count()).select_from(KpiAttachment).where(KpiAttachment.goal_sheet_id == GS)) == 5
    assert db.scalar(select(func.count()).select_from(CommentAttachment)) == 10
