"""reset-demo (design 04 §6): drop every table, rebuild the schema with Alembic, seed the layers that exist,
set the clock to the start date. Used by Demo tools, scripts/reset-demo.ps1 and every scenario."""
from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.core import clock
from app.core.config import BACKEND_DIR, settings
from app.data.db import SessionLocal, engine
from app.data.seed.config_seed import EXPECTED_L1, seed_l1
from app.data.seed.goal_seed import EXPECTED_L3, seed_l3
from app.data.seed.library_seed import EXPECTED_L2, seed_l2
from app.data.seed.loader import EXPECTED_L0, seed_l0
from app.data.seed.midyear_seed import EXPECTED_L4, seed_l4
from app.data.seed.norm_seed import EXPECTED_L6, seed_l6
from app.data.seed.yearend_seed import EXPECTED_L5, seed_l5

LAYERS = ['L0', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6']    # L1 INC-2, L2 INC-3, L3 INC-5, L4 INC-6, L5 INC-7, L6 INC-8


def rebuild_schema() -> None:
    with engine.begin() as conn:
        conn.execute(text('DROP SCHEMA public CASCADE'))
        conn.execute(text('CREATE SCHEMA public'))
    cfg = Config(str(BACKEND_DIR / 'alembic.ini'))
    cfg.set_main_option('script_location', str(BACKEND_DIR / 'alembic'))
    command.upgrade(cfg, 'head')


def seed_all(db) -> dict:
    counts = seed_l0(db)
    if counts != EXPECTED_L0:
        raise RuntimeError(f'Seed L0 counts {counts} != expected {EXPECTED_L0}')
    l1 = seed_l1(db)
    if l1 != EXPECTED_L1:
        raise RuntimeError(f'Seed L1 counts {l1} != expected {EXPECTED_L1}')
    l2 = seed_l2(db)
    if l2 != EXPECTED_L2:
        raise RuntimeError(f'Seed L2 counts {l2} != expected {EXPECTED_L2}')
    l3 = seed_l3(db)
    if l3 != EXPECTED_L3:
        raise RuntimeError(f'Seed L3 counts {l3} != expected {EXPECTED_L3}')
    l4 = seed_l4(db)
    if l4 != EXPECTED_L4:
        raise RuntimeError(f'Seed L4 counts {l4} != expected {EXPECTED_L4}')
    l5 = seed_l5(db)
    if l5 != EXPECTED_L5:
        raise RuntimeError(f'Seed L5 counts {l5} != expected {EXPECTED_L5}')
    l6 = seed_l6(db)
    if l6 != EXPECTED_L6:
        raise RuntimeError(f'Seed L6 counts {l6} != expected {EXPECTED_L6}')
    counts = {**counts, **l1, **l2, **l3, **l4, **l5, **l6}
    clock.set_today(db, settings.start_date)
    return counts


def reset_demo() -> dict:
    rebuild_schema()
    with SessionLocal() as db:
        counts = seed_all(db)
        db.commit()
    return {'layers': LAYERS, 'counts': counts, 'today': settings.start_date.isoformat()}
