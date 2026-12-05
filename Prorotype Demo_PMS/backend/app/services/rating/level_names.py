"""The Vietnamese name of each level of the fixed scale (xlsx Rating_Scale, column "Nhãn (VN)"): 3A → "Đạt kỳ vọng",
4A → "Đạt một phần". The table rating_scale keeps only the English label (field_map.yaml), so the names are read once from
the same extract of the sheet the seed reads (spec/raw), never typed by hand."""
from functools import cache

from app.data.seed.loader import rows


@cache
def names_vn() -> dict[str, str]:
    return {c[0]: c[3] for c in rows('Rating_Scale', r'\d[AB]')}


def name_vn(level: str | None) -> str | None:
    return names_vn().get(level) if level else None
