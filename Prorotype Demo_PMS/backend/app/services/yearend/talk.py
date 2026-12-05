"""Trao đổi Year-End nội bộ L1 ↔ HR (BR-37.2, BR-37.3, PM-22, VIS-6; docx 4.9; brief INC-07 "INC-7b" AC-b6).

- Many rounds between the person rating (L1, backup or new L1) and Campus HR / Corporate HR, on the whole goal sheet or on one
  KPI; plain text up to 1.000 letters; Feedback phase YE-HR. No edit, no delete, no files, no reactions (BR-37.2 only says
  "nhiều vòng"); no notification (8.4 has no type for it).
- Open from the Year-End of the cycle until the goal sheet is published (window.talk_block); talking never reopens the
  rating (BR-37.3). Who writes: ye_actions.TALK (PM-22 C: L1 team, Campus HR campus except goal sheets of a Campus HR,
  Corporate HR all; never on one's own goal sheet, DR-29). The employee never sees it (core/visibility.py ye_talk)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.feedback_tables import Feedback
from app.data.goal_tables import GoalSheet
from app.services.goal import build
from app.services.midyear import my_actions, rater
from app.services.midyear.view_parts import at
from app.services.org.people import display_name
from app.services.yearend import ye_actions

PHASE = 'YE-HR'
MAX_LEN = 1000


def of_sheet(db: Session, gs: GoalSheet) -> list[Feedback]:
    q = (select(Feedback).where(Feedback.goal_sheet_id == gs.goal_sheet_id, Feedback.phase == PHASE)
         .order_by(Feedback.created_at, Feedback.feedback_id))
    return list(db.scalars(q))


def add(db: Session, actor: Actor, gs: GoalSheet, kpi_code: str | None, content: str | None) -> Feedback:
    g = actions.ensure(db, actor, ye_actions.TALK, gs, my_actions.relations(db, actor, gs))
    text = (content or '').strip()
    if not text:
        raise RuleError('VALIDATION', 'Nhập nội dung trao đổi', {'content': 'Nhập nội dung trao đổi'})
    if len(text) > MAX_LEN:
        raise RuleError('VALIDATION', f'Trao đổi tối đa {MAX_LEN} chữ', {'content': f'Tối đa {MAX_LEN} chữ'})
    kpi_code = kpi_code or None
    if kpi_code and kpi_code not in {x.kpi_code for x in build.lines(db, gs)}:
        raise RuleError('VALIDATION', f'{gs.goal_sheet_id} không có KPI {kpi_code}')
    acting = rater.acting_for(db, gs, actor.emp_code) if g.role == 'L1' else None
    row = Feedback(goal_sheet_id=gs.goal_sheet_id, kpi_code=kpi_code, phase=PHASE, from_emp_code=actor.emp_code,
                   from_role=my_actions.ROLE_NAME[g.role], on_behalf_of=acting, content=text, created_at=clock.now(db))
    db.add(row)
    db.flush()
    return row


def view(db: Session, gs: GoalSheet, me: str | None) -> list[dict]:
    return [{'id': f.feedback_id, 'kpi_code': f.kpi_code, 'author': display_name(db, f.from_emp_code), 'emp_code': f.from_emp_code,
             'role': f.from_role, 'acting_for': display_name(db, f.on_behalf_of) if f.on_behalf_of else None,
             'at': at(f.created_at), 'content': f.content, 'mine': f.from_emp_code == me} for f in of_sheet(db, gs)]
