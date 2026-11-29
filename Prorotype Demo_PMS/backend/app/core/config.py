"""Settings from backend/.env (design 04 §1). Tests set PMS_DB=test to use the pms_test database; the reviewer uses PMS_DB=review."""
import datetime as dt
import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / '.env', extra='ignore')

    database_url: str
    test_database_url: str
    review_database_url: str = ''
    jwt_secret: str
    jwt_hours: int = 12
    demo_mode: bool = True
    demo_password: str
    spec_dir: Path = PROJECT_DIR / 'spec'
    start_date: dt.date = dt.date(2026, 1, 1)       # system date after reset-demo (design 01 §3)

    def db_url(self) -> str:
        which = os.environ.get('PMS_DB', 'demo')
        return {'demo': self.database_url, 'test': self.test_database_url, 'review': self.review_database_url}[which]


settings = Settings()
