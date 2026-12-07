"""Checks when saving a KPI (Data_Dictionary KPI, BR-42.3, BR-42.4) and the lock of BR-42.2.
Each check returns {field: message} so the form shows the reason under the right input."""
from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import rich_text
from app.data.library_tables import Kpi, Kra
from app.data.template_tables import Template, TemplateKpiLine

FIELDS = ('kra_code', 'kpi_name', 'description', 'unit', 'progress_type', 'direction', 'cumulative', 'target',
          'achievement_input', 'data_source')
LOCKED_IN_PUBLISHED = ('target', 'progress_type', 'direction', 'cumulative', 'achievement_input')     # BR-42.2
LABEL = {'target': 'target', 'progress_type': 'cách đo', 'direction': 'chiều tốt', 'cumulative': 'cộng dồn trong năm',
         'achievement_input': 'Auto Rating'}
CHOICES = {'progress_type': ('Percentage', 'Number'), 'direction': ('Higher', 'Lower'), 'cumulative': ('Y', 'N'),
           'achievement_input': ('Manual', 'Automation')}
MAX = {'kpi_name': 100, 'unit': 20, 'data_source': 60}       # Data_Dictionary Text(n); description: 500 letters with format


def _text(v) -> str | None:
    s = (v or '').strip() if isinstance(v, str) or v is None else str(v)
    return s or None


def _decimal(v) -> Decimal | None:
    if v is None or v == '':
        return None
    try:
        return Decimal(str(v))
    except InvalidOperation:
        return Decimal('NaN')


def clean(d: dict) -> dict:
    out = {f: _text(d.get(f)) for f in FIELDS if f != 'target'}
    out['target'] = _decimal(d.get('target'))
    out['description'] = rich_text.clean(d.get('description'))     # CR-015 mục 4
    return out


def field_errors(db: Session, d: dict, kpi: Kpi | None) -> dict[str, str]:
    """d = clean(form). kpi = the saved KPI when editing (its KRA is chosen once, at creation)."""
    e = {}
    if kpi is None:
        kra = db.get(Kra, d['kra_code']) if d['kra_code'] else None
        if kra is None:
            e['kra_code'] = 'Chọn KRA của KPI'
        elif kra.status != 'Active':
            e['kra_code'] = f'{kra.kra_code} đang {kra.status}: chỉ tạo KPI trong KRA Active (CR-014)'
    elif d['kra_code'] and d['kra_code'] != kpi.kra_code:
        e['kra_code'] = 'KRA của KPI chọn một lần lúc tạo (mã KPI theo tiền tố của KRA)'
    for f, n in MAX.items():
        if d[f] and len(d[f]) > n:
            e[f] = f'Tối đa {n} ký tự'
    if not d['kpi_name']:
        e['kpi_name'] = 'Tên KPI bắt buộc'
    if (msg := rich_text.error(d['description'], 500, 'Mô tả', required=True)):
        e['description'] = msg
    for f, allowed in CHOICES.items():
        if d[f] not in allowed:
            e[f] = 'Chọn ' + ' hoặc '.join(allowed)
    t = d['target']
    if t is None:
        e['target'] = 'Target bắt buộc'
    elif not t.is_finite() or t <= 0:
        e['target'] = 'Target là số lớn hơn 0 (progress = achievement ÷ target)'
    elif t.as_tuple().exponent < -4 or t >= Decimal('1e10'):
        e['target'] = 'Target tối đa 4 chữ số thập phân'
    if d['achievement_input'] == 'Automation' and not d['data_source']:
        e['data_source'] = 'KPI Automation phải ghi nguồn dữ liệu (hệ thống đồng bộ achievement)'
    if d['cumulative'] == 'Y' and d['progress_type'] == 'Number':
        e['cumulative'] = 'Chỉ KPI cách đo Percentage được cộng dồn trong năm; KPI Number luôn là N (BR-42.3)'
    if d['direction'] == 'Lower' and d['progress_type'] == 'Number':
        # rubric puts 1A on the highest numbers (BR-08.1): a KPI Number "lower is better" would get its levels upside down;
        # Percentage turns the ratio round instead (progress = target ÷ achievement, OPS-02: 2 errors for target 3 = 150%)
        e['direction'] = 'KPI cách đo Number chỉ có chiều tốt Higher; KPI càng thấp càng tốt chọn cách đo Percentage (BR-42.4)'
    return e


def templates_using(db: Session, kpi_code: str) -> list[Template]:
    """Templates (bản gốc) that hold the KPI, Published first."""
    q = (select(Template).join(TemplateKpiLine, TemplateKpiLine.template_code == Template.template_code)
         .where(TemplateKpiLine.kpi_code == kpi_code).order_by(Template.template_code))
    return sorted(db.scalars(q).unique(), key=lambda t: (t.status != 'Published', t.template_code))


def published_codes(db: Session, kpi_code: str) -> list[str]:
    return [t.template_code for t in templates_using(db, kpi_code) if t.status == 'Published']


def lock_reason(codes: list[str]) -> str:
    return f'KPI đang nằm trong template Published: {", ".join(codes)}. Revoke các template đó trước (BR-42.2)'


def locked_fields(db: Session, kpi: Kpi) -> dict[str, str]:
    codes = published_codes(db, kpi.kpi_code)
    return {f: lock_reason(codes) for f in LOCKED_IN_PUBLISHED} if codes else {}


def lock_errors(db: Session, kpi: Kpi, d: dict) -> dict[str, str]:
    """BR-42.2: a locked attribute may be sent unchanged, never changed."""
    locked = locked_fields(db, kpi)
    return {f: msg for f, msg in locked.items() if d[f] != getattr(kpi, f)}
