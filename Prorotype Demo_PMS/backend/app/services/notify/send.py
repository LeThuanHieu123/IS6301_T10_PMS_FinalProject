"""Send a notification of one catalogue type through its 8.4 setting (BR-32.1): a type switched off sends nothing.
The content is the 8.4 template with the variables filled in; the bell title is the type title."""
import re

from sqlalchemy.orm import Session

from app.core import notifications
from app.data.config_tables import NotificationSetting
from app.services.notify.catalog import BY_CODE

VAR = re.compile(r'\{([^{}]+)\}')


def render(template: str, values: dict[str, str]) -> str:
    return VAR.sub(lambda m: str(values.get(m.group(1), m.group(0))), template)


def notify(db: Session, event_code: str, recipients: list[str], values: dict[str, str], link: str | None = None) -> int:
    """Returns how many people got it (0 when the type is off in 8.4)."""
    t = BY_CODE[event_code]
    setting = db.get(NotificationSetting, event_code)
    if setting is None or setting.enabled != 'Y':
        return 0
    return notifications.send(db, recipients, event_code, t.title, render(setting.template, values), link)
