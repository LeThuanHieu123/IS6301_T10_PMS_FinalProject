"""INC-7a scenarios (start from reset-demo; real service calls with the right actor; brief INC-07 "INC-7a" Dữ liệu):

S-YE2026     15/10/2026, after S-MYCLOSE2026: on 01/10 the cycles move to Year-End; on 05/10 the outside systems send the
             Year-End numbers (COM-03 of EMP-022 = 36 giờ, TS-10.1, TS-36.3) and Demo tools syncs them; 06/10 - 14/10
             everybody self-rates Year-End (mức = gợi ý) except EMP-022 (left for the BA lead: TS-10.1, TS-34.1), EMP-023
             (TS-05.2), EMP-027 and EMP-074 (TS-18.1); EMP-038 (flag Mid-Year chưa hoàn tất) and EMP-040 self-rate on 10/10
             (TS-31.2). EMP-021 fills the Year-End Tổng kết before he submits.
S-YEDUE2026  07/11/2026, continues S-YE2026 (TS-18.1): 20/10 EMP-023 self-rates; 28/10 Campus HR EMP-027 extends EMP-022 to
             04/11; 29/10 Corporate HR EMP-004 extends EMP-074 (a Campus HR) to 03/11; 30/10 EMP-022 saves a draft; 01/11
             EMP-027 (not extended) is locked YE Self-Missing; 03/11 EMP-027 extends EMP-022 again to 06/11; 04/11 EMP-074 is
             locked; 07/11 EMP-022 is locked (5B, flag Thiếu self-rating, his draft kept)."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs
from app.data.goal_tables import GoalSheet
from app.scenarios.inc6_midyear import close_2026
from app.scenarios.midyear_steps import sheet
from app.scenarios.registry import Scenario, register
from app.scenarios.yearend_steps import extend_as, feed_all, rate_self, save_draft

LATER = ('EMP-022', 'EMP-023', 'EMP-027', 'EMP-074', 'EMP-038', 'EMP-040')
BOXES_021 = {'achievements': 'Hoàn thành chương trình khối 9 đúng tiến độ; 2 học sinh đạt giải cấp thành phố.',
             'action_plan': 'Năm tới phụ trách thêm câu lạc bộ khoa học của trường.'}


def _go(db: Session, d: dt.date) -> None:
    jobs.advance_to(db, d)


def ye_2026(db: Session) -> None:
    close_2026(db)
    _go(db, dt.date(2026, 10, 5))
    feed_all(db, {('EMP-022', 'COM-03'): Decimal(36)})
    todo = list(db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026', GoalSheet.status == 'MY Completed',
                                                   GoalSheet.emp_code.not_in(LATER)).order_by(GoalSheet.emp_code)))
    plan: dict[dt.date, list[GoalSheet]] = {}
    for i, gs in enumerate(todo):
        plan.setdefault(dt.date(2026, 10, 6) + dt.timedelta(days=i % 9), []).append(gs)
    for day in sorted(plan):
        _go(db, day)
        for gs in plan[day]:
            rate_self(db, gs, boxes=BOXES_021 if gs.emp_code == 'EMP-021' else None)
        if day == dt.date(2026, 10, 10):
            rate_self(db, sheet(db, 'EMP-038'))
            rate_self(db, sheet(db, 'EMP-040'))


def ye_due_2026(db: Session) -> None:
    ye_2026(db)
    _go(db, dt.date(2026, 10, 20))
    rate_self(db, sheet(db, 'EMP-023'))
    _go(db, dt.date(2026, 10, 28))
    extend_as(db, 'EMP-027', sheet(db, 'EMP-022'), dt.date(2026, 11, 4), 'Nghỉ ốm 3 ngày, có giấy của bệnh viện')
    _go(db, dt.date(2026, 10, 29))
    extend_as(db, 'EMP-004', sheet(db, 'EMP-074'), dt.date(2026, 11, 3), 'Đi tập huấn tuyển sinh của tập đoàn 27/10 - 30/10')
    _go(db, dt.date(2026, 10, 30))
    save_draft(db, sheet(db, 'EMP-022'), [{'kpi_code': 'ACA-01', 'achievement': Decimal(80), 'level': '3A'},
                                          {'kpi_code': 'COM-02', 'achievement': Decimal(90)}])
    _go(db, dt.date(2026, 11, 3))
    extend_as(db, 'EMP-027', sheet(db, 'EMP-022'), dt.date(2026, 11, 6), 'Bổ sung minh chứng dự giờ tháng 10')


register(Scenario('S-YE2026', 'Year-End đang chạy ngày 15/10/2026: gần hết đã tự đánh giá; EMP-022 chưa tự đánh giá (TS-10.1, '
                  'TS-34.1), EMP-023 (TS-05.2), EMP-027 / EMP-074 (TS-18.1) chưa; sau S-MYCLOSE2026', dt.date(2026, 10, 15), ye_2026, 'INC-7'))
register(Scenario('S-YEDUE2026', 'TS-18.1 ngày 07/11/2026: EMP-022 được gia hạn hai lần tới 06/11 rồi hết hạn (5B), EMP-074 do '
                  'Corporate HR gia hạn, EMP-027 hết hạn 31/10; sau S-YE2026', dt.date(2026, 11, 7), ye_due_2026, 'INC-7'))
