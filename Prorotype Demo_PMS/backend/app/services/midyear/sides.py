"""The two sides of a rating (BR-17.3): where each side keeps its box, its edited flag, its level, its note, its files,
and which status / event / time column its Submit uses (statuses.yaml submit_my_self, submit_my_l1). `phase` says which
round the side belongs to (MY here; Year-End sides live in services/yearend/sides.py, INC-7): the progress base, the
Feedback type of the nhận xét (MY-SELF / YE-SELF …), the file set and the Tổng kết row follow it."""
from dataclasses import dataclass

from app.core.actions import Action
from app.services.midyear import my_actions


@dataclass(frozen=True)
class Side:
    name: str            # Employee / L1 (KPI Attachment side)
    ach: str             # goal_line column of the achievement box
    edited: str          # goal_line flag: the person typed his own number (BR-18.1, BR-18.2)
    level: str           # goal_line column of the level picked
    save: Action
    submit: Action
    file: Action
    event: str
    role: str            # role in statuses.yaml
    submitted_at: str | None    # goal_sheet column (None: Year-End reads the audit log, INC-7a)
    phase: str = 'MY'


SELF = Side('Employee', 'my_self_achievement', 'my_self_ach_edited', 'my_self_level', my_actions.SAVE_SELF,
            my_actions.SUBMIT_SELF, my_actions.FILE_SELF, 'submit_my_self', 'EMP', 'my_self_submitted_at')
L1 = Side('L1', 'my_l1_achievement', 'my_l1_ach_edited', 'my_l1_level', my_actions.SAVE_L1, my_actions.SUBMIT_L1,
          my_actions.FILE_L1, 'submit_my_l1', 'L1', 'my_l1_submitted_at')
BY_NAME = {'Employee': SELF, 'L1': L1}
