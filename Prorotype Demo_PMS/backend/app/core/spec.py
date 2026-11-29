"""Load spec/*.yaml once (design 04 §1-§5). The code never copies business content of the spec; it reads it from here.

Permission cells (design 04 §5): column SYS accepts only 'X'; columns CHR / CAHR / L1 / EMP follow
'<rights>/<scope>[ <condition>]' with rights in C R U A X and scope in all / campus / team / self.
A cell that does not match raises SpecError at load time.
"""
import functools
import re
from dataclasses import dataclass, field

import yaml

from app.core.config import settings

ROLES = ('CHR', 'CAHR', 'L1', 'EMP')
SCOPES = ('all', 'campus', 'team', 'self')
CELL = re.compile(r'^([CRUAX]+)/(all|campus|team|self)(?:\s+(\S.*))?$')   # condition only after a space (G3 finding 5)
ROW_KEYS = {'id', 'key', 'owner', 'CHR', 'CAHR', 'L1', 'EMP', 'SYS', 'note', 'also'}


class SpecError(Exception):
    pass


@dataclass(frozen=True)
class Grant:
    rights: frozenset[str]
    scope: str
    condition: str = ''


@dataclass
class PermissionRow:
    id: str
    key: str
    owner: str
    grants: dict[str, Grant] = field(default_factory=dict)
    system: bool = False


@dataclass(frozen=True)
class Transition:
    entity: str
    sources: tuple[str, ...]
    to: str
    event: str
    actor: str
    owner: str
    br: tuple[str, ...]
    guard: str = ''


def _load(name):
    with open(settings.spec_dir / name, encoding='utf-8') as f:
        return yaml.safe_load(f)


def parse_cell(value: str, where: str) -> Grant:
    m = CELL.match(str(value).strip())
    if not m or len(set(m.group(1))) != len(m.group(1)):
        raise SpecError(f'{where}: cell "{value}" does not match <rights>/<scope>[ <condition>]')
    return Grant(frozenset(m.group(1)), m.group(2), (m.group(3) or '').strip())


def parse_row(r: dict) -> PermissionRow:
    """One permissions.yaml row: unknown keys, malformed cells and a SYS cell other than 'X' are refused."""
    unknown = set(r) - ROW_KEYS
    if unknown:
        raise SpecError(f'{r.get("id")}: unknown keys {sorted(unknown)}')
    row = PermissionRow(r['id'], r['key'], r['owner'])
    for role in ROLES:
        if r.get(role):
            row.grants[role] = parse_cell(r[role], f'{r["id"]}.{role}')
    if r.get('SYS') is not None:
        if str(r['SYS']).strip() != 'X':
            raise SpecError(f'{r["id"]}.SYS: only "X" is allowed, got "{r["SYS"]}"')
        row.system = True
    return row


class Spec:
    def __init__(self):
        st = _load('statuses.yaml')
        self.states: dict[str, list[str]] = {e: v['states'] for e, v in st.items()}
        self.transitions: dict[str, list[Transition]] = {}
        for ent, v in st.items():
            lst = []
            for t in v.get('transitions', []):
                src = (t['from'],) if isinstance(t['from'], str) else tuple(t['from'])
                lst.append(Transition(ent, src, t['to'], t['event'], t['actor'], t['owner'], tuple(t.get('br', [])), t.get('guard', '')))
            self.transitions[ent] = lst
        pm = _load('permissions.yaml')
        self.permissions: dict[str, PermissionRow] = {}
        for r in pm['rows']:
            row = parse_row(r)
            self.permissions[row.id] = row
        self.visibility = {r['id']: r for r in pm['visibility']['rows']}
        menu_access = _load('menu_access.yaml')
        self.menus = menu_access['menus']
        self.no_role_menus = frozenset(menu_access['no_role'])          # DR-32: account without any role
        self.milestones = _load('milestones.yaml')['planned']
        self.glossary = {t['term']: t for t in _load('glossary.yaml')['terms']}

    def menu_for(self, roles: set[str]) -> list[dict]:
        if not roles:
            return [m for m in self.menus if m['id'] in self.no_role_menus]
        return [m for m in self.menus if any(m.get(r) == 'Y' for r in roles)]


@functools.lru_cache(maxsize=1)
def get_spec() -> Spec:
    return Spec()
