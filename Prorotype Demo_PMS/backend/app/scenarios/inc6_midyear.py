"""INC-6 scenarios (start from reset-demo; real service calls with the right actor; brief INC-06 "Dữ liệu"):

S-MY2026       01/07/2026, after S-REQ2026: EMP-022 submits goals late (02/06); the outside systems send the Mid-Year
               numbers on 05/06 (COM-03 of EMP-022 = 15 giờ, TS-36.1); everybody else self-rates 06/06 - 19/06 except
               EMP-022 (left for the BA lead, TS-36.1), EMP-038 (never, TS-31.1), EMP-040 (25/07, TS-31.1); EMP-031 and
               EMP-032 are still Assigned. TS-09.1 comments in C02 (10/06 - 12/06, 26/06). The L1s rate half of the
               self-rated goal sheets 22/06 - 30/06 (EMP-037 rates EMP-039 on 25/06, picking 3B on ACA-01 with a note).
               CR-025: in the C02 talk EMP-039 and EMP-037 reply to each other (TS-09.2), Campus HR C02 reacts Thích then
               Hoan hô and EMP-039 reacts Yêu thích to his own comment (TS-09.3); EMP-039 (and EMP-021) fill the Tổng kết
               tab before they Submit, EMP-037 fills his own for EMP-039 (TS-42).
               CR-026: the same talk goes to the 3rd tier (13/06 EMP-039 answers the tier-2 reply, 14/06 EMP-037 answers that: the
               new reply stays in tier 3 and says "trả lời Phan Trọng Nghĩa", TS-09.2) and 15/06 EMP-039 comments on ACA-01 with a
               picture of his timetable (TS-09.4).
S-MYCLOSE2026  01/08/2026, continues S-MY2026: EMP-022 self-rates on 06/07 (ACA-01 = 80, TS-36.1), EMP-020 rates him
               on 10/07 with 12 giờ on COM-03 (4B, TS-36.2), their Tổng kết boxes TS-42.1 / TS-42.2; the other L1s finish by 14/07;
               EMP-040 self-rates on
               25/07, EMP-037 rates her on 30/07; on 01/08 the system closes Mid-Year: EMP-038 flagged (no self),
               EMP-031 / EMP-032 goals submitted by the system then flagged (BR-43.6).
S-TS31         01/08/2026, a branch like S-REAPPLY2026: as S-MYCLOSE2026 but EMP-048 (C03) never submits goals, so the
               system submits his goals at the close (TS-31.1 "C03: EMP-048 còn Assigned")."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs
from app.data.goal_tables import GoalSheet
from app.scenarios.inc4_campus import requests_2026
from app.scenarios.inc5_goal import NOT_SUBMITTED, submit_as_employee
from app.scenarios.midyear_steps import comment, feed_all, rate_l1, rate_self, react, reply, sheet
from app.scenarios.registry import Scenario, register
from app.scenarios.sample_image import timetable_png

LATER = ('EMP-022', 'EMP-038', 'EMP-040')          # not self-rated by 19/06 (TS-36.1, TS-31.1)
SELF_BOXES = {                                      # Tổng kết of the employee, filled before Submit (TS-42.1)
    'EMP-039': {'achievements': 'Hoàn thành 10 / 12 buổi dự giờ; giáo án khối 7 được tổ chuyên môn dùng chung.',
                'challenges': 'Điểm dự giờ tháng 5 còn dưới chuẩn của trường.',
                'action_plan': 'Học khóa bồi dưỡng dự giờ tháng 7 và đăng ký dự giờ lại.'},
    'EMP-021': {'achievements': 'Hoàn thành giáo án học kỳ 2 trước hạn một tuần.', 'action_plan': 'Hỗ trợ giáo viên mới của tổ.'},
    'EMP-022': {'achievements': 'Hoàn thành 20 giờ bồi dưỡng chuyên môn trên LMS.',
                'action_plan': 'Học thêm khóa phương pháp dạy tích cực và dự giờ hai đồng nghiệp.'},
}
L1_BOXES = {                                        # Tổng kết of the L1, filled before he Submits (TS-42.2)
    'EMP-039': {'strengths': 'Giáo án chắc, chủ động trao đổi với tổ chuyên môn.',
                'improvements': 'Tăng điểm dự giờ; tổ chức hoạt động nhóm tốt hơn.'},
    'EMP-022': {'strengths': 'Giảng dạy chắc, được học viên đánh giá cao.', 'improvements': 'Chủ động chia sẻ giáo án với tổ.'},
}
ACA01_NOTE = 'Chọn 3B theo kết quả dự giờ tháng 6 của tổ chuyên môn, chưa theo số của nửa năm đầu.'


def _go(db: Session, d: dt.date) -> None:
    jobs.advance_to(db, d)


def _sheets(db: Session, status: str) -> list[GoalSheet]:
    return list(db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026', GoalSheet.status == status)
                           .order_by(GoalSheet.emp_code)))


def _by_day(sheets: list[GoalSheet], first: dt.date, days: int) -> dict[dt.date, list[GoalSheet]]:
    out: dict[dt.date, list[GoalSheet]] = {}
    for i, gs in enumerate(sheets):
        out.setdefault(first + dt.timedelta(days=i % days), []).append(gs)
    return out


def my_2026(db: Session, not_submitted: tuple[str, ...] = NOT_SUBMITTED) -> None:
    requests_2026(db, not_submitted)
    _go(db, dt.date(2026, 6, 2))
    submit_as_employee(db, sheet(db, 'EMP-022'))
    _go(db, dt.date(2026, 6, 5))
    feed_all(db, {('EMP-022', 'COM-03'): Decimal(15)})
    todo = [gs for gs in _sheets(db, 'Goal Submitted') if gs.emp_code not in LATER]
    plan = _by_day(todo, dt.date(2026, 6, 6), 14)
    talk: dict[str, int] = {}
    for day in sorted(plan):
        _go(db, day)
        for gs in plan[day]:
            rate_self(db, gs, boxes=SELF_BOXES.get(gs.emp_code))
        if day == dt.date(2026, 6, 10):
            emp039 = sheet(db, 'EMP-039')
            talk['aca'] = comment(db, 'EMP-037', emp039, 'ACA-01',
                                  'Điểm dự giờ của em còn dưới chuẩn của trường, em xem lại phần tổ chức hoạt động nhóm nhé.')
            comment(db, 'EMP-037', emp039, None, 'Nửa năm đầu em làm tốt phần giáo án; cần tăng điểm dự giờ.')
        if day == dt.date(2026, 6, 11):
            talk['mine'] = comment(db, 'EMP-039', sheet(db, 'EMP-039'), 'ACA-01', 'Dạ em đã đăng ký dự giờ lại tháng 6 với tổ chuyên môn.')
            talk['reply'] = reply(db, 'EMP-039', sheet(db, 'EMP-039'), talk['aca'], 'Dạ em sẽ gửi lịch dự giờ cho thầy trước 15/06.')
        if day == dt.date(2026, 6, 12):
            comment(db, 'EMP-041', sheet(db, 'EMP-039'), None, 'Phòng nhân sự ghi nhận; tháng 7 có khóa bồi dưỡng dự giờ cho giáo viên.')
            talk['tier2'] = reply(db, 'EMP-037', sheet(db, 'EMP-039'), talk['reply'], 'Thầy đã nhận lịch, thầy sẽ dự giờ ngày 20/06.')   # TS-09.2
            react(db, 'EMP-041', sheet(db, 'EMP-039'), talk['mine'], 'like')                                                       # TS-09.3
            react(db, 'EMP-041', sheet(db, 'EMP-039'), talk['mine'], 'clap')
            react(db, 'EMP-039', sheet(db, 'EMP-039'), talk['mine'], 'love')
            react(db, 'EMP-037', sheet(db, 'EMP-039'), talk['reply'], 'like')
        if day == dt.date(2026, 6, 13):
            talk['tier3'] = reply(db, 'EMP-039', sheet(db, 'EMP-039'), talk['tier2'], 'Dạ em cảm ơn thầy, em sẽ chuẩn bị bài dạy cho buổi 20/06.')
        if day == dt.date(2026, 6, 14):
            reply(db, 'EMP-037', sheet(db, 'EMP-039'), talk['tier3'], 'Em gửi thầy phiếu dự kiến bài dạy trước ngày 18/06 nhé.')      # tier 3 again
        if day == dt.date(2026, 6, 15):
            comment(db, 'EMP-039', sheet(db, 'EMP-039'), 'ACA-01', 'Em gửi thầy ảnh lịch dự giờ đã đăng ký với tổ chuyên môn.',
                    [('lich_du_gio.png', timetable_png())])                                                                       # TS-09.4
    rated = _sheets(db, 'MY Self-Rated')
    first = [gs for i, gs in enumerate(rated) if i % 2 == 0 and gs.emp_code != 'EMP-039']
    plan = _by_day(first, dt.date(2026, 6, 22), 9)
    for day in sorted(set(plan) | {dt.date(2026, 6, 25), dt.date(2026, 6, 26)}):
        _go(db, day)
        for gs in plan.get(day, []):
            rate_l1(db, gs)
        if day == dt.date(2026, 6, 25):
            rate_l1(db, sheet(db, 'EMP-039'), picks={'ACA-01': ('3B', ACA01_NOTE)}, boxes=L1_BOXES['EMP-039'])
        if day == dt.date(2026, 6, 26):
            comment(db, 'EMP-039', sheet(db, 'EMP-039'), None, 'Em cảm ơn thầy, em sẽ cải thiện điểm dự giờ trong học kỳ 2.')


def close_2026(db: Session, not_submitted: tuple[str, ...] = NOT_SUBMITTED) -> None:
    my_2026(db, not_submitted)
    _go(db, dt.date(2026, 7, 6))
    rate_self(db, sheet(db, 'EMP-022'), {'ACA-01': Decimal(80)}, boxes=SELF_BOXES['EMP-022'])
    _go(db, dt.date(2026, 7, 10))
    rate_l1(db, sheet(db, 'EMP-022'), {'COM-03': Decimal(12)}, boxes=L1_BOXES['EMP-022'])
    plan = _by_day(_sheets(db, 'MY Self-Rated'), dt.date(2026, 7, 13), 2)
    for day in sorted(plan):
        _go(db, day)
        for gs in plan[day]:
            rate_l1(db, gs)
    _go(db, dt.date(2026, 7, 25))
    rate_self(db, sheet(db, 'EMP-040'))
    _go(db, dt.date(2026, 7, 30))
    rate_l1(db, sheet(db, 'EMP-040'))


def ts31(db: Session) -> None:
    close_2026(db, NOT_SUBMITTED + ('EMP-048',))


register(Scenario('S-MY2026', 'Mid-Year đang chạy ngày 01/07/2026: gần hết đã tự đánh giá, L1 đánh giá một nửa; comment TS-09.1 ở C02; '
                  'EMP-022 chưa tự đánh giá (TS-36.1), sau S-REQ2026', dt.date(2026, 7, 1), my_2026, 'INC-6'))
register(Scenario('S-MYCLOSE2026', 'Mid-Year đã đóng ngày 01/08/2026: EMP-038 có cờ, EMP-031 / EMP-032 hệ thống nộp mục tiêu thay '
                  '(TS-31.1, TS-36), sau S-MY2026', dt.date(2026, 8, 1), close_2026, 'INC-6'))
register(Scenario('S-TS31', 'TS-31.1: như S-MYCLOSE2026 nhưng EMP-048 (C03) chưa nộp mục tiêu tới 31/07, hệ thống nộp thay',
                  dt.date(2026, 8, 1), ts31, 'INC-6'))
