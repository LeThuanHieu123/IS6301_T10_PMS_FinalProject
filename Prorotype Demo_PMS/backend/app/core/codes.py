"""Codes made by the system (DR-44, docx mục 7.1, CR-009): nobody types or changes a code; a code once given stays.

    yearly('POL-2026', taken)  -> POL-2026, or POL-2026-02, -03 ... when the base is taken (largest + 1)
    sequence('KRA', taken, 2)  -> KRA-10 (largest number + 1), used from INC-3 (KRA, KPI, template), INC-4 (REQ)
Codes that do not follow the pattern (master data such as POL-2027-C05) are left alone and never counted.
"""
import re
from collections.abc import Iterable


def yearly(base: str, taken: Iterable[str]) -> str:
    taken = set(taken)
    if base not in taken:
        return base
    pat = re.compile(re.escape(base) + r'-(\d{2,})$')
    last = max([int(m.group(1)) for t in taken if (m := pat.match(t))] + [1])
    return f'{base}-{last + 1:02d}'


def sequence(prefix: str, taken: Iterable[str], width: int) -> str:
    pat = re.compile(re.escape(prefix) + r'-(\d+)$')
    last = max([int(m.group(1)) for t in taken if (m := pat.match(t))] + [0])
    return f'{prefix}-{last + 1:0{width}d}'
