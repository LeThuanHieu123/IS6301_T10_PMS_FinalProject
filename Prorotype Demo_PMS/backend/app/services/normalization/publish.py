"""Publish one pool (PM-34; BR-24.1, BR-44.5, DR-23, DR-25, BR-37.4, BR-29.2, DR-31; statuses.yaml publish_pool ×3).
Allowed by actions.PUBLISH (nobody waits for the L1, nobody without a level; a pool of nobody is allowed). One command:
- goal sheets Normalized → Published, published_date = system date. From now on the goal sheet keeps the L1 of the publish
  day (services/goal/l1.py never moves a Published one, BR-29.2, DR-31), the talk L1 ↔ HR is closed (window.talk_block,
  BR-37.4) and the employee sees his result (core/visibility.py);
- Normalization Records Applied → Confirmed (system, DR-23);
- the cycle of the campus Normalization → Published;
- RESULT_PUBLISHED to the people of the pool and to those with YE Manager-Missing still Active (they read "Chưa có kết quả";
  a person who left is not told, review G4.8 lượt 1 F3).
A board revision that changed since the screen read it is refused (DR-05, pool.check_revision)."""
from sqlalchemy.orm import Session

from app.core import actions, clock, state_machine
from app.core.context import SYSTEM, Actor
from app.data.config_tables import AppraisalCycle
from app.services.normalization import pool as P
from app.services.normalization.actions import PUBLISH
from app.services.normalization.apply import record_key
from app.services.notify.send import notify


def publish(db: Session, actor: Actor, c: AppraisalCycle, rev: int | None = None) -> int:
    actions.ensure(db, actor, PUBLISH, c, set())
    P.check_revision(db, c, rev)
    today = clock.today(db)
    parts = P.split(db, c)
    done = 0
    for gs, _ in parts['members']:
        if gs.status == 'Normalized':
            state_machine.transition(db, 'Goal Sheet', gs, gs.goal_sheet_id, 'publish_pool', actor, 'CHR')
            gs.published_date = today
            gs.revision += 1
            done += 1
    for rec in P.records(db, c):
        if rec.status == 'Applied':
            state_machine.transition(db, 'Normalization Record', rec, record_key(c, rec.scope_type, rec.pool_or_emp),
                                     'publish_pool', SYSTEM, 'SYS')
    state_machine.transition(db, 'Appraisal Cycle', c, f'{c.cycle_code} {c.org_code}', 'publish_pool', actor, 'CHR',
                             reason=f'Publish pool {c.org_code}: {done} người')
    people = [gs.emp_code for gs, _ in parts['members'] if gs.status == 'Published']
    people += [gs.emp_code for gs, e in parts['missing'] if e.status == 'Active']
    notify(db, 'RESULT_PUBLISHED', people, {'chu kỳ': c.cycle_name}, link='/my-review')
    db.flush()
    return done
