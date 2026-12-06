"""Menu 8.4 Notification (PM-38): the 23 types of docs/design/05 (DR-33, v29). Every role reads them (v21, CR-024);
only Corporate HR switches, edits the content and the reminder days."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.stamp_models import Stamp
from app.core.permissions import Granted, grants, require
from app.data.db import get_db
from app.services.notify import settings

router = APIRouter(prefix='/api')


class SettingOut(BaseModel):
    event_code: str
    title: str
    group: str                 # event | reminder
    stage: str
    when: str
    source: str
    recipients: list[str]
    variables: list[str]
    enabled: bool
    template: str
    offset_days: list[int] | None
    updated_by: str
    updated: Stamp | None = None      # người / thời gian cập nhật (CR-015 mục 3)


class SettingList(BaseModel):
    rows: list[SettingOut]
    can_edit: bool                    # Corporate HR only (PM-38 U); the other roles only read (CR-024)


class SettingIn(BaseModel):
    enabled: bool
    template: str
    offset_days: list[int] | None = None


@router.get('/notification-settings', response_model=SettingList)
def list_settings(found: list[Granted] = Depends(require('PM-38', 'R')), db: Session = Depends(get_db)):
    return {'rows': settings.list_settings(db), 'can_edit': bool(grants(found[0].actor, 'PM-38', 'U'))}


@router.put('/notification-settings/{event_code}', response_model=SettingOut)
def save_setting(event_code: str, data: SettingIn, found: list[Granted] = Depends(require('PM-38', 'U')),
                 db: Session = Depends(get_db)):
    return settings.update(db, found[0].actor.emp_code, event_code, data.enabled, data.template, data.offset_days)
