"""The employee side of the Year-End rating (BR-17.3): Achievement (Emp.) = ye_self_achievement, its edited flag, its level,
the nhận xét YE-SELF, the Year-End files, statuses.yaml submit_ye_self. The time of the Submit is read from the audit log
(no column, brief INC-07 "INC-7a"). The L1 side comes with INC-7b."""
from app.services.midyear.sides import Side
from app.services.yearend import ye_actions

SELF = Side('Employee', 'ye_self_achievement', 'ye_self_ach_edited', 'ye_self_level', ye_actions.SAVE_SELF,
            ye_actions.SUBMIT_SELF, ye_actions.FILE_SELF, 'submit_ye_self', 'EMP', None, 'YE')
BY_NAME = {'Employee': SELF}
