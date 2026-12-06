"""Shapes of the steps of a review and of the lines of its deadline bar (CR-031, decision 0034; services/rating/steps.py,
services/rating/notice_lines.py), sent in the Mid-Year and the Year-End block."""
from typing import Literal

from pydantic import BaseModel


class ReviewStep(BaseModel):
    key: str                                    # self / l1 / done (Mid-Year) / norm / publish (Year-End)
    title: str                                  # "Tự đánh giá"
    state: Literal['done', 'current', 'upcoming', 'missed', 'skipped']
    warn: bool                                  # a missing side (5B, no L1 rating) or the flag "Mid-Year chưa hoàn tất"
    chip: str | None                            # "Đang chờ", "Chưa Submit", "Quá hạn", "Thiếu L1 rating"
    note: str                                   # "Đã Submit 12/07/2026", "Đã đóng 31/07/2026 · chưa hoàn tất"
    link: Literal['results'] | None             # "Xem kết quả": the tab Tổng kết, block "Kết quả Year-End"


class NoticeLine(BaseModel):
    text: str
    kind: Literal['open', 'lock', 'action']     # lock = shown with a lock; action = the bar turns amber
