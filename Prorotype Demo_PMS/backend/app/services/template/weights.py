"""Two-tier weights of a template (BR-02, BR-03; docx 6.4) and what blocks Publish (BR-38.6), worked out on a template
content (content.py), so the same checks hold for the bản gốc being edited and, in INC-4, for a campus version.
Weights are in % (30 = 30%)."""
from decimal import Decimal, InvalidOperation

from app.services.template.rubric import range_errors

HUNDRED = Decimal(100)


def dec(v) -> Decimal:
    return Decimal(str(v))


def pct(v) -> str:
    """30.00 → '30', 33.50 → '33.5' (shown as '33.5%')."""
    d = dec(v).normalize()
    return f'{d:f}'


def weight_error(v, kind: str) -> str | None:
    """BR-02.1 (docs v26): every KRA and every KPI in its KRA weighs more than 0 up to 100%, required; 0% is refused on save,
    in the template and in the campus version (DR-10: C01 setting VB-02 of TPL-TCH from 20% to 0%, or KRA Teaching Quality
    to 0%, is refused). Numeric(5,2) so at most 2 decimals. `kind` = 'KRA' or 'KPI', the word in the message."""
    if v is None or v == '':
        return f'Bắt buộc nhập trọng số {kind}, lớn hơn 0% (BR-02.1)'
    try:
        d = dec(v)
    except InvalidOperation:
        return f'Trọng số {kind} là số lớn hơn 0 tới 100 (BR-02.1)'
    if not d.is_finite() or not 0 <= d <= HUNDRED:
        return f'Trọng số {kind} lớn hơn 0 tới 100% (BR-02.1)'
    if d == 0:
        return f'Trọng số {kind} phải lớn hơn 0% (DR-10)'
    if d.as_tuple().exponent < -2:
        return 'Trọng số tối đa 2 chữ số thập phân'
    return None


def effective(kra_weight, weight_in_kra) -> Decimal:
    """BR-03.2: effective weight = KRA weight × KPI weight in the KRA (ACA-03 in TPL-TCH: 35 × 60 ÷ 100 = 21)."""
    return (dec(kra_weight) * dec(weight_in_kra) / HUNDRED).quantize(Decimal('0.0001'))


def kra_total(content: dict) -> Decimal:
    return sum((dec(k['kra_weight']) for k in content['kras']), Decimal(0))


def kpi_total(kra: dict) -> Decimal:
    return sum((dec(p['weight_in_kra']) for p in kra['kpis']), Decimal(0))


def weight_problems(content: dict) -> list[str]:
    """BR-02.2: KRA total = 100% and KPI total of each KRA = 100%; BR-02.4 (docs v26): every KRA is checked inside, no
    KRA at 0% is left out any more."""
    out = []
    total = kra_total(content)
    if total != HUNDRED:
        out.append(f'Tổng trọng số KRA {pct(total)}%, cần 100%')
    for k in content['kras']:
        if kpi_total(k) != HUNDRED:
            out.append(f'{k["kra_code"]} {k["kra_name"]}: tổng trọng số KPI {pct(kpi_total(k))}%, cần 100%')
    return out


def publish_problems(content: dict) -> list[tuple[str, str]]:
    """Everything that blocks Publish (BR-38.6): no campus in Cơ sở áp dụng (v18), weights, a KPI that is not Active,
    a rubric that breaks the range rule."""
    out = [('BR-38.6', 'Chọn ít nhất một campus ở Cơ sở áp dụng')] if content.get('applicable_campus_codes') == [] else []
    out += [('BR-02.2', m) for m in weight_problems(content)]
    off = [f'{k["kra_code"]} ({k["kra_status"]})' for k in content['kras'] if k.get('kra_status', 'Active') != 'Active']
    if off:
        out.append(('BR-38.6', 'KRA chưa Active: ' + ', '.join(off)))          # CR-014 mục 1, like a KPI
    drafts = [f'{p["kpi_code"]} ({p["kpi_status"]})' for k in content['kras'] for p in k['kpis'] if p['kpi_status'] != 'Active']
    if drafts:
        out.append(('BR-38.6', 'KPI chưa Active: ' + ', '.join(drafts)))
    bad = [p['kpi_code'] for k in content['kras'] for p in k['kpis'] if range_errors(levels_of(p))]
    if bad:
        out.append(('BR-38.6', 'Rubric sai quy tắc range: ' + ', '.join(bad)))
    return out


def levels_of(kpi_entry: dict) -> list[dict]:
    """Rubric of a content entry with Decimal ranges (content stores numbers as text)."""
    return [{**lv, 'range_from': None if lv['range_from'] is None else dec(lv['range_from']),
             'range_to': None if lv['range_to'] is None else dec(lv['range_to'])} for lv in kpi_entry['rubric']]
