"""Publish one campus (PM-34; BR-24.1, BR-24.2, BR-44.4, BR-44.5, DR-23, DR-25, BR-37.4, BR-29.2, DR-31; statuses.yaml
publish_pool ×3; CR-033, decision 0035 B5). Allowed by actions.PUBLISH (nobody waits for the L1; a campus of nobody is
allowed). One command, one transaction:
0. people still without a level (Pre-Normalized) get No Change 0% with the reason typed in the confirm box: Corporate HR
   applies a level with a reason before publish (DR-25, BR-44.4), now from that box. The reason is required then (BR-24.2).
   The campus has no level yet → one level No Change for the campus (one history row); it has one → No Change for each
   of them on his own (a campus level never covers a late entry by itself, DR-25);
1. goal sheets Normalized → Published, published_date = system date. From now on the goal sheet keeps the L1 of the publish
   day (services/goal/l1.py never moves a Published one, BR-29.2, DR-31), the talk L1 ↔ HR is closed (window.talk_block,
   BR-37.4) and the employee sees his result (core/visibility.py);
2. Normalization Records Applied → Confirmed (system, DR-23);
3. the cycle of the campus Normalization → Published;
4. RESULT_PUBLISHED to the people of the campus and to those with YE Manager-Missing still Active (they read "Chưa có kết
   quả"; a person who left is not told, review G4.8 lượt 1 F3);
5. the settings in force are kept for this cycle (BR-27.3, snapshot.py; CR-034 B4): its board and tab Cài đặt read them
   from now on, so editing the settings later never moves a result already published.
A board revision that changed since the screen read it is refused (DR-05, pool.check_revision), checked once at the start
so the levels of step 0 never make the publish refuse itself.
`ask` gives the confirm box its numbers (counts only, never the codes of the people, decision 0035 A8, C1)."""
from sqlalchemy.orm import Session

from app.core import actions, clock, state_machine
from app.core.context import SYSTEM, Actor
from app.data.config_tables import AppraisalCycle
from app.services.normalization import apply, settings, snapshot
from app.services.normalization import pool as P
from app.services.normalization.actions import PUBLISH, publish_block
from app.services.notify.send import notify
from app.services.yearend.window import l1_last


def ask(db: Session, c: AppraisalCycle) -> dict:
    """What the confirm box of Publish says: people of the campus, with a level, still without one (→ No Change 0%), the
    level of the campus, people waiting for the L1 and the latest date of the L1 (policy of the cycle), the block."""
    parts = P.split(db, c)
    pending = sum(1 for gs, _ in parts['members'] if gs.status == 'Pre-Normalized')
    rec, keep = P.pool_record(db, c), settings.no_change(db)
    lv = settings.level(db, rec.level_code) if rec else None
    block = publish_block(db, c)
    return {'people': len(parts['members']), 'normalized': len(parts['members']) - pending, 'pending': pending,
            'pool_level': {'level_code': lv.level_code, 'name': lv.name, 'pct': f'{lv.pct:f}'} if lv else None,
            'waiting': len(parts['waiting']), 'l1_last_date': l1_last(db, c).isoformat(),
            'no_change': {'level_code': keep.level_code, 'name': keep.name, 'pct': f'{keep.pct:f}'},
            'block': {'code': block[0], 'message': block[1]} if block else None}


def _keep_scores(db: Session, actor: Actor, c: AppraisalCycle, reason: str | None) -> None:
    """Step 0: No Change 0% with the reason for everybody still Pre-Normalized; nothing when there is nobody."""
    pending = [gs for gs in P.members(db, c) if gs.status == 'Pre-Normalized']
    if not pending:
        return
    why, code = apply.check_reason(reason), settings.no_change(db).level_code
    if P.pool_record(db, c) is None:
        apply.apply_pool(db, actor, c, code, why)
    else:
        for gs in pending:
            apply.apply_person(db, actor, gs, code, why)


def publish(db: Session, actor: Actor, c: AppraisalCycle, rev: int | None = None, reason: str | None = None) -> int:
    actions.ensure(db, actor, PUBLISH, c, set())
    P.check_revision(db, c, rev)
    _keep_scores(db, actor, c, reason)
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
            state_machine.transition(db, 'Normalization Record', rec, apply.record_key(c, rec.scope_type, rec.pool_or_emp),
                                     'publish_pool', SYSTEM, 'SYS')
    state_machine.transition(db, 'Appraisal Cycle', c, f'{c.cycle_code} {c.org_code}', 'publish_pool', actor, 'CHR',
                             reason=f'Publish campus {c.org_code}: {done} nhân viên')
    people = [gs.emp_code for gs, _ in parts['members'] if gs.status == 'Published']
    people += [gs.emp_code for gs, e in parts['missing'] if e.status == 'Active']
    notify(db, 'RESULT_PUBLISHED', people, {'chu kỳ': c.cycle_name}, link='/my-review')
    snapshot.keep(db, actor, c)
    db.flush()
    return done
