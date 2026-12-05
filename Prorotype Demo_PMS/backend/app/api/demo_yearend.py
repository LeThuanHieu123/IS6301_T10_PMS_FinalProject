"""Demo tools: "Sinh đánh giá Year-End cho người còn lại" (only in demo mode; CR-001 row 4, decision 0009 C3; brief INC-07
"INC-7b"). After the BA lead rates one person himself and moves the demo clock, every goal sheet of 2026 still open gets its
self rating and its L1 rating through the services, so normalization (INC-8) has its pools."""
from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.demo_guard import demo_router
from app.core.auth import current_actor
from app.core.context import Actor
from app.data.db import get_db
from app.scenarios import yearend_l1_steps

router = demo_router()


class Generated(BaseModel):
    self: int                                   # self ratings submitted
    l1: int                                     # L1 ratings submitted (then scored, Pre-Normalized)
    skipped: int                                # self window closed and nobody may rate now, or nobody rates the goal sheet


@router.post('/year-end/generate', response_model=Generated)
def generate(_: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return yearend_l1_steps.generate(db)
