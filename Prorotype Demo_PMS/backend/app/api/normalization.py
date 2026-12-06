"""Menu 4 Normalization (brief INC-08 "INC-8" mục API; Corporate HR only, MN-4): pools of a year, Calibration Board of a
pool (PM-32), preview (BR-28.1), level for the pool or one person (PM-33), publish (PM-34), the history of the rounds and
the Settings (PM-36; of the cycle being viewed: a published one shows its snapshot, read only, BR-27.3). Rules live in
services/normalization."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.normalization_models import (
    Board,
    NormCycle,
    NormLevelIn,
    PoolRow,
    Preview,
    PreviewIn,
    PublishIn,
    RecordRow,
    SettingsIn,
    SettingsOut,
)
from app.core import actions as A
from app.core.context import Actor
from app.core.errors import NotFound
from app.core.permissions import Granted, require
from app.data.config_tables import AppraisalCycle
from app.data.db import get_db
from app.data.goal_tables import GoalSheet
from app.data.org_tables import OrgUnit
from app.services.cycle.options import cycle_options
from app.services.normalization import actions, apply, board, history, publish, settings, snapshot
from app.services.normalization import pool as P

router = APIRouter(prefix='/api')


def _board(db: Session, actor: Actor, c: AppraisalCycle) -> dict:
    return board.board(db, c, A.allowed_actions(db, actor, actions.ALL, c, set()), publish.ask(db, c))


@router.get('/pools/cycles', response_model=list[NormCycle])
def pool_cycles(found: list[Granted] = Depends(require('PM-32', 'R')), db: Session = Depends(get_db)):
    """Selector "Chu kỳ" of menu 4, the same as menu 3 (CR-033 B8): cycle name, newest first."""
    years = P.cycle_years(db)
    names = cycle_options(db, [code for code, _ in years], found[0].actor.org_code)
    return [{**o, 'year': year} for o, (_, year) in zip(names, years, strict=True)]


@router.get('/pools', response_model=list[PoolRow])
def list_pools(year: int, found: list[Granted] = Depends(require('PM-32', 'R')), db: Session = Depends(get_db)):
    out = []
    for c in P.cycles_of_year(db, year):
        if c.status == 'Draft':
            continue
        parts, n, rec = P.split(db, c), board.numbers(db, c), P.pool_record(db, c)
        out.append({'cycle_id': c.id, 'cycle_code': c.cycle_code, 'org_code': c.org_code,
                    'org_name': db.get(OrgUnit, c.org_code).org_name, 'cycle_status': c.status, 'people': len(parts['members']),
                    'waiting': len(parts['waiting']), 'missing': len(parts['missing']),
                    'suggested_pct': board.s4(n['suggested']),
                    'pool_pct': board.s4(settings.level(db, rec.level_code).pct) if rec else None,
                    'published': c.status in ('Published', 'Closed')})
    return out


@router.get('/pools/{cycle_id}/board', response_model=Board)
def get_board(cycle_id: int, found: list[Granted] = Depends(require('PM-32', 'R')), db: Session = Depends(get_db)):
    return _board(db, found[0].actor, P.cycle(db, cycle_id))


@router.post('/pools/{cycle_id}/preview', response_model=Preview)
def preview(cycle_id: int, data: PreviewIn, found: list[Granted] = Depends(require('PM-32', 'R')), db: Session = Depends(get_db)):
    return board.preview(db, P.cycle(db, cycle_id), data.level_code, data.people)


@router.post('/pools/{cycle_id}/level', response_model=Board)
def level_pool(cycle_id: int, data: NormLevelIn, found: list[Granted] = Depends(require('PM-33', 'X')), db: Session = Depends(get_db)):
    c = P.cycle(db, cycle_id)
    apply.apply_pool(db, found[0].actor, c, data.level_code, data.reason, data.revision)
    return _board(db, found[0].actor, c)


@router.post('/goal-sheets/{gs_id}/norm-level', response_model=Board)
def level_person(gs_id: str, data: NormLevelIn, found: list[Granted] = Depends(require('PM-33', 'X')), db: Session = Depends(get_db)):
    gs = db.get(GoalSheet, gs_id)
    if gs is None:
        raise NotFound('Không có goal sheet này')
    c = apply.apply_person(db, found[0].actor, gs, data.level_code, data.reason, data.revision)
    return _board(db, found[0].actor, c)


@router.post('/pools/{cycle_id}/publish', response_model=Board)
def publish_pool(cycle_id: int, data: PublishIn | None = None, found: list[Granted] = Depends(require('PM-34', 'X')),
                 db: Session = Depends(get_db)):
    c = P.cycle(db, cycle_id)
    publish.publish(db, found[0].actor, c, data.revision if data else None, data.reason if data else None)
    return _board(db, found[0].actor, c)


@router.get('/pools/{cycle_id}/records', response_model=list[RecordRow])
def records(cycle_id: int, found: list[Granted] = Depends(require('PM-32', 'R')), db: Session = Depends(get_db)):
    return history.rows(db, P.cycle(db, cycle_id))


def _settings(db: Session, actor: Actor, cycle_id: int | None) -> dict:
    """Settings of the cycle being viewed (BR-27.3): the snapshot of a published one (read only), else those in force."""
    c = P.cycle(db, cycle_id) if cycle_id else None
    return {**settings.view(db, snapshot.kept(db, c)),
            'allowed_actions': A.allowed_actions(db, actor, [actions.SAVE_SETTINGS], c, set())}


@router.get('/normalization/settings', response_model=SettingsOut)
def get_settings(cycle_id: int | None = None, found: list[Granted] = Depends(require('PM-36', 'R')), db: Session = Depends(get_db)):
    return _settings(db, found[0].actor, cycle_id)


@router.put('/normalization/settings', response_model=SettingsOut)
def save_settings(data: SettingsIn, found: list[Granted] = Depends(require('PM-36', 'U')), db: Session = Depends(get_db)):
    actor = found[0].actor
    A.ensure(db, actor, actions.SAVE_SETTINGS, P.cycle(db, data.cycle_id) if data.cycle_id else None, set())
    settings.save(db, actor, [x.model_dump() for x in data.guideline], data.min_pool_size)
    return _settings(db, actor, data.cycle_id)
