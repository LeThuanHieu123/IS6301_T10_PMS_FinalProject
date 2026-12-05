"""The two sides of the Year-End rating (BR-17.3): Achievement (Emp.) = ye_self_achievement and Achievement (Manager) =
ye_l1_achievement, their edited flags, their levels, the nhận xét YE-SELF / YE-L1, the Year-End files, statuses.yaml
submit_ye_self / submit_ye_l1. The time of each Submit is read from the audit log (no column, brief INC-07)."""
from app.services.midyear.sides import Side
from app.services.yearend import ye_actions

SELF = Side('Employee', 'ye_self_achievement', 'ye_self_ach_edited', 'ye_self_level', ye_actions.SAVE_SELF,
            ye_actions.SUBMIT_SELF, ye_actions.FILE_SELF, 'submit_ye_self', 'EMP', None, 'YE')
L1 = Side('L1', 'ye_l1_achievement', 'ye_l1_ach_edited', 'ye_l1_level', ye_actions.SAVE_L1, ye_actions.SUBMIT_L1,
          ye_actions.FILE_L1, 'submit_ye_l1', 'L1', None, 'YE')
BY_NAME = {'Employee': SELF, 'L1': L1}
