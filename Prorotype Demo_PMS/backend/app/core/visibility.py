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
Year-End and normalization blocks are added by INC-7 .. INC-8 here."""
from app.data.goal_tables import GoalSheet

MY_SELF, MY_L1, MY_COMMENTS = 'my_self', 'my_l1', 'my_comments'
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
    raise ValueError(f'Unknown block {block}')


def side_block(phase: str, side: str) -> str:
    """Files follow the rating of their side (BR-46.4): Employee → self block, L1 → L1 block."""
    if phase != 'MY':
        raise ValueError(f'Phase {phase} comes with INC-7')
    return MY_SELF if side == 'Employee' else MY_L1
