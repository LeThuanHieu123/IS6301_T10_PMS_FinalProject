"""Who is acting: the logged-in user with derived roles, or the System (jobs, system tasks)."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Actor:
    emp_code: str | None            # None = System
    roles: frozenset[str] = field(default_factory=frozenset)   # subset of CHR, CAHR, L1, EMP
    username: str | None = None
    org_code: str | None = None     # org unit of the employee (campus of a Campus HR)

    @property
    def is_system(self) -> bool:
        return self.emp_code is None


SYSTEM = Actor(emp_code=None, roles=frozenset({'SYS'}))
