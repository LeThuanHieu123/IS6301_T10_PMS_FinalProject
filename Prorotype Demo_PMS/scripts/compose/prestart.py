"""Migrate and seed the PostgreSQL database before starting the demo API."""

from alembic import command
from alembic.config import Config

from app.data.db import SessionLocal
from app.data.seed.reset import seed_all
from app.data.system_tables import SystemClock


def main() -> None:
    command.upgrade(Config('alembic.ini'), 'head')
    with SessionLocal.begin() as db:
        # The seed commits the demo clock and sample data in the same transaction.
        if db.get(SystemClock, 1) is None:
            counts = seed_all(db)
            print(f'Demo data initialized ({len(counts)} groups).')
        else:
            print('Demo data already initialized.')


if __name__ == '__main__':
    main()
