"""Who sees which block of a goal sheet, by stage (docx 5.1.1 Bảng 3, BR-36, BR-46.4; design 04 §4). The one place for
INC-6 .. INC-9: every API that returns appraisal data filters through `can_see`, none writes its own rule.

The viewer kind is the role of the read grant picked for this goal sheet (permissions.pick on PM-17):
  EMP  = the employee himself (own appraisal: only this kind, even for an HR or an L1, DR-29, BR-36.9);
  L1   = the person rating now (the L1, a backup of an L1 who left, or a new L1: scope team, BR-45.2, BR-29.4);
  CAHR = a Campus HR of the campus (never on a goal sheet of a Campus HR, BR-36.9);
  CHR  = a Corporate HR.

Mid-Year blocks (INC-6, brief INC-06 "Ai thấy gì"):
  my_self      self rating Mid-Year (Achievement (Emp.), level, nhận xét, files of the employee): the employee always
               (draft too); others once the employee submitted (PM-19, BR-46.4).
  my_l1        L1 rating Mid-Year (Achievement (Manager), level, nhận xét, files of the L1): the rater always (draft too,
               the next rater continues it); the employee once the L1 submitted (BR-36.7); Campus HR / Corporate HR once
               submitted (BR-36.2 made like Year-End).
  my_comments  comment Mid-Year (VIS-1): every reader (writing is PM-20 + the window, services/midyear/window.py).
Year-End blocks (INC-7a, brief INC-07 "INC-7a"; the L1 side widens with INC-7b, normalization with INC-8):
  ye_self      self rating Year-End (Achievement (Emp.), level, nhận xét, files, Tổng kết of the employee): the employee
               always (draft too); others once he submitted (VIS-2, PM-19). A goal sheet locked at the due date without a
               Submit (self_missing, BR-34.2) never shows the draft to others: they see 5B on every KPI (ye_self_5b).
  ye_self_5b   the 5B of a missing self rating: everybody but the employee, once the goal sheet is locked.
  ye_l1        L1 rating Year-End (Achievement (Manager), level, nhận xét YE-L1, files and Tổng kết of the L1; INC-7b): the
               person rating always (draft too: the backup or a new L1 goes on with it, BR-45.3, BR-29.3); Campus HR /
               Corporate HR once the L1 submitted (BR-36.2, BR-36.4, VIS-3 - VIS-5); the employee only after publish (VIS-4,
               INC-8).
  ye_score     scores of the Year-End before normalization (KPI, KRA, self total, L1 total, total and its level, BR-20,
               PM-31): the person rating, Campus HR, Corporate HR once the L1 submitted; never the employee (VIS-4).
  ye_talk      the internal talk L1 ↔ HR (YE-HR, BR-37.2, VIS-6): the person rating, Campus HR, Corporate HR; never the
               employee."""
from app.data.goal_tables import GoalSheet

MY_SELF, MY_L1, MY_COMMENTS = 'my_self', 'my_l1', 'my_comments'
YE_SELF, YE_SELF_5B, YE_L1, YE_SCORE, YE_TALK = 'ye_self', 'ye_self_5b', 'ye_l1', 'ye_score', 'ye_talk'
YE_AFTER_SELF = ('YE Self-Rated', 'YE Self-Missing', 'YE Manager-Rated', 'YE Manager-Missing', 'Pre-Normalized', 'Normalized',
                 'Published')     # Status_Catalog order after the Year-End self rating
YE_AFTER_L1 = ('YE Manager-Rated', 'Pre-Normalized', 'Normalized', 'Published')   # the L1 submitted his Year-End rating
KINDS = ('EMP', 'L1', 'CAHR', 'CHR')


def can_see(kind: str, block: str, gs: GoalSheet) -> bool:
    if kind not in KINDS:
        return False
    if block == MY_SELF:
        return kind == 'EMP' or gs.my_self_submitted_at is not None
    if block == MY_L1:
        return kind == 'L1' or gs.my_l1_submitted_at is not None
    if block == MY_COMMENTS:
        return True
    if block == YE_SELF:
        return kind == 'EMP' or (gs.status in YE_AFTER_SELF and gs.self_missing != 'Y')
    if block == YE_SELF_5B:
        return kind != 'EMP' and gs.status in YE_AFTER_SELF and gs.self_missing == 'Y'
    if block == YE_L1:
        return kind == 'L1' or (kind in ('CAHR', 'CHR') and gs.status in YE_AFTER_L1) or (kind == 'EMP' and gs.status == 'Published')
    if block == YE_SCORE:
        return kind != 'EMP' and gs.status in YE_AFTER_L1
    if block == YE_TALK:
        return kind != 'EMP'
    raise ValueError(f'Unknown block {block}')


def side_block(phase: str, side: str) -> str:
    """Files follow the rating of their side (BR-46.4): Employee → self block, L1 → L1 block."""
    if phase == 'YE':
        return YE_SELF if side == 'Employee' else YE_L1
    if phase != 'MY':
        raise ValueError(f'Unknown phase {phase}')
    return MY_SELF if side == 'Employee' else MY_L1
