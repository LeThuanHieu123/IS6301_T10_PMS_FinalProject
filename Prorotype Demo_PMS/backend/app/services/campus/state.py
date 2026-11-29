"""Where a campus stands with one template (docx 5.2 A, C, D): the bản gốc versions, the bản đang dùng, its campus part,
the items a new version changed, and what the campus gets when it follows everything without approval (BR-40.4)."""
import copy

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFound, RuleError
from app.data.campus_tables import CampusRequest, CampusSnapshot
from app.data.template_tables import CampusTemplate, Template, TemplateVersion
from app.services.campus import cycle_of, items


def row_in(db: Session, code: str, org: str, cycle_id: int) -> CampusTemplate | None:
    return db.scalar(select(CampusTemplate).where(CampusTemplate.template_code == code, CampusTemplate.org_code == org,
                                                  CampusTemplate.cycle_id == cycle_id))


def row(db: Session, code: str, org: str, cycle_code: str | None = None) -> CampusTemplate:
    """The template at a campus in the cycle asked for, else in the cycle the campus works on (cycle_of.pick)."""
    c = cycle_of.pick(db, org, cycle_code)
    ct = row_in(db, code, org, c.id) if c is not None else None
    if ct is None:
        where = f'{c.cycle_code} của {org}' if c is not None else org
        raise NotFound(f'{code} chưa có bản campus ở {where} (template chưa publish hoặc chu kỳ chưa kích hoạt)')
    return ct


def version(db: Session, code: str, v: int) -> dict:
    tv = db.scalar(select(TemplateVersion).where(TemplateVersion.template_code == code, TemplateVersion.version == v))
    return copy.deepcopy(tv.content)


def latest_version(db: Session, code: str) -> int:
    return db.get(Template, code).version


def latest(db: Session, code: str) -> dict:
    """Bản gốc the campus would take now: the last published version (a Revoked template keeps its last one)."""
    return version(db, code, latest_version(db, code))


def current(db: Session, ct: CampusTemplate) -> dict | None:
    """Bản đang dùng of the cycle (BR-40.2); None until the Campus HR presses Apply in this cycle (BR-39.2)."""
    snap = db.get(CampusSnapshot, ct.current_snapshot_id) if ct.current_snapshot_id else None
    return copy.deepcopy(snap.content) if snap else None


def reference_id(ct: CampusTemplate) -> int | None:
    """Snapshot the campus builds on: its bản đang dùng, else the one carried from the cycle before (BR-40.7)."""
    return ct.current_snapshot_id or ct.carried_snapshot_id


def reference(db: Session, ct: CampusTemplate) -> dict | None:
    sid = reference_id(ct)
    snap = db.get(CampusSnapshot, sid) if sid else None
    return copy.deepcopy(snap.content) if snap else None


def part_keys(ct: CampusTemplate) -> list[str]:
    """Items of the campus part in force (BR-40.1)."""
    return [x['key'] for x in ct.override_lines or []]


def changed_keys(db: Session, ct: CampusTemplate) -> list[str]:
    """Items a new bản gốc version changed against the version the campus is on (BR-40.3: the change icons). Only while
    the campus is New with a bản đang dùng on an older version."""
    if ct.status != 'New' or reference_id(ct) is None or ct.base_version >= latest_version(db, ct.template_code):
        return []
    return items.diff(version(db, ct.template_code, ct.base_version), latest(db, ct.template_code))


def follow_all(db: Session, ct: CampusTemplate) -> dict:
    """The bản gốc version now, plus the campus part a new version did not touch (BR-40.4, docx 5.2 D: "phần campus đã
    được duyệt mà version mới không đụng tới thì không phải duyệt lại"). In a new cycle the base is the version carried
    from the cycle before (BR-40.7): with no newer bản gốc, this is exactly the carried version."""
    out, cur = latest(db, ct.template_code), reference(db, ct)
    if cur is not None:
        touched = set(changed_keys(db, ct))
        for key in part_keys(ct):
            if key not in touched:
                items.take(out, cur, key)
    return out


def shown(db: Session, ct: CampusTemplate) -> dict:
    """What the template detail shows a Campus HR: the bản đang dùng, else the carried one, else the bản gốc."""
    cur = reference(db, ct)
    return cur if cur is not None else latest(db, ct.template_code)


def check_revision(ct: CampusTemplate, rev: int | None) -> None:
    """DR-05 for the bản campus: two Campus HR of one campus (C01 has 3) on the same screen; the later write is refused."""
    if rev != ct.revision:
        raise RuleError('DR-05', f'Bản campus {ct.template_code} ({ct.org_code}) vừa được đổi (lần đổi thứ {ct.revision}, bạn đang '
                                 f'xem lần thứ {rev}). Tải lại trang để xem bản mới rồi làm lại (DR-05).')


def bump(ct: CampusTemplate) -> None:
    ct.revision += 1


def pending(db: Session, ct: CampusTemplate) -> CampusRequest | None:
    q = select(CampusRequest).where(CampusRequest.template_code == ct.template_code, CampusRequest.org_code == ct.org_code,
                                    CampusRequest.cycle_id == ct.cycle_id, CampusRequest.status == 'Waiting Approval')
    return db.scalar(q)


def approved(db: Session, ct: CampusTemplate) -> CampusRequest | None:
    """The request whose approval waits for the Campus HR to press Apply (status Approved, decision 0022 B2)."""
    if ct.status != 'Approved':
        return None
    q = (select(CampusRequest).where(CampusRequest.template_code == ct.template_code, CampusRequest.org_code == ct.org_code,
                                     CampusRequest.cycle_id == ct.cycle_id, CampusRequest.status == 'Approved')
         .order_by(CampusRequest.reviewed_at.desc(), CampusRequest.req_code.desc()))
    return db.scalars(q).first()
