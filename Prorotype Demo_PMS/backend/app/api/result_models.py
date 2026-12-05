"""Response shape of a level result (decision 0032, CR-029): the level of each KRA and of the goal sheet for the self side,
the L1 side and both, levels only (1A - 5B), never a score. Mid-Year sends it now (services/midyear/result.py); the
Year-End block can send the same shape for its final rating (decision 0032 B3)."""
from pydantic import BaseModel


class KraLevels(BaseModel):
    kra_code: str
    kra_name: str
    kra_weight: float
    self: str | None                            # None = not visible to the viewer, or a KPI of the KRA has no level yet
    l1: str | None
    level: str | None                           # both sides: only when the viewer sees both and both are complete


class LevelResult(BaseModel):
    self_weight: float | None                   # Self : L1 of the policy fixed into the cycle (30 : 70); None = no policy yet
    l1_weight: float | None
    kras: list[KraLevels]
    self_level: str | None
    l1_level: str | None
    level: str | None
    label: str | None                           # Vietnamese name of `level` (Rating_Scale "Nhãn (VN)"): "Đạt kỳ vọng"
