"""Step 1 of plan 3.2: copy every row of the source xlsx (and the docx text by section) into spec/raw/ without interpreting it.

Usage: python tools/extract_raw.py            (reads the course docx / xlsx, writes spec/raw/*.json and spec/SOURCE.lock)

- Reads the xlsx twice (formulas and cached values). A formula cell without a cached value means the file was not
  recalculated by Excel after the build: the script stops, because golden values would be wrong (plan 3.4).
- Every row gets a stable key (ID columns per sheet), the raw cell texts and a sha256 of the normalised texts.
- The docx is split by heading; each section gets a hash, so check_drift can tell which section changed.
"""
import datetime as dt
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import docx
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
BUSINESS_DOCS = ROOT.parent / 'Buiness Docs'   # repo root: 'Buiness Docs' sits next to 'Prorotype Demo_PMS'
DOCX = BUSINESS_DOCS / 'PMS_Dinh_huong_Do_an_PTTK_HTTT_NC.docx'
XLSX = BUSINESS_DOCS / 'Master Data_đồ án' / 'PMS_Master_Data_Mau.xlsx'
RAW = ROOT / 'spec' / 'raw'
LOCK = ROOT / 'spec' / 'SOURCE.lock'

# number of leading columns that identify a row in each sheet (default 2)
KEY_COLS = {'Business_Rules': 1, 'Test_Scenarios': 1, 'Entity_Overview': 1, 'Data_Flow': 1, 'Org_Unit': 1,
            'Department': 1, 'Designation': 1, 'Employee': 1, 'User_Account': 1, 'Functional_Role': 1, 'KRA': 1,
            'KPI_Library': 1, 'Template_Library': 1, 'Rating_Scale': 1, 'README': 1}


def norm(v) -> str:
    if v is None:
        return ''
    if isinstance(v, float):
        return repr(round(v, 6))
    if isinstance(v, (dt.date, dt.datetime)):
        return v.strftime('%d/%m/%Y')
    return ' '.join(str(v).split())


def sha(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def file_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def uncalculated_formulas():
    """Formula cells without a <v> element = never calculated (openpyxl writes formulas without values).
    A formula that Excel calculated to "" still has <v></v>, so it is not reported."""
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
          'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
    rel_ns = '{http://schemas.openxmlformats.org/package/2006/relationships}'
    bad = []
    with zipfile.ZipFile(XLSX) as z:
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels')).iter(rel_ns + 'Relationship')}
        for s in wb.iter('{%s}sheet' % ns['m']):
            target = rels[s.get('{%s}id' % ns['r'])].lstrip('/')
            path = target if target.startswith('xl/') else 'xl/' + target
            root = ET.fromstring(z.read(path))
            for c in root.iter('{%s}c' % ns['m']):
                if c.find('m:f', ns) is not None and c.find('m:v', ns) is None:
                    bad.append(f'{s.get("name")}!{c.get("r")}')
    return bad


def extract_xlsx():
    missing = uncalculated_formulas()
    if missing:
        raise SystemExit(f'{len(missing)} formula cells were never calculated (open the xlsx in Excel, recalc, save): '
                         + ', '.join(missing[:10]))
    wv = openpyxl.load_workbook(XLSX, data_only=True)
    out = {}
    for ws in wv.worksheets:
        rows, seen = [], {}
        k = KEY_COLS.get(ws.title, 2)
        for r_idx, row in enumerate(ws.iter_rows(), start=1):
            cells = [norm(c.value) for c in row]
            while cells and cells[-1] == '':
                cells.pop()
            if not cells:
                continue
            key = ' | '.join(x for x in cells[:k] if x) or f'row{r_idx}'
            seen[key] = seen.get(key, 0) + 1
            if seen[key] > 1:
                key = f'{key} #{seen[key]}'
            rows.append({'row': r_idx, 'key': key, 'cells': cells, 'hash': sha('\x1f'.join(cells))[:16]})
        out[ws.title] = rows
    return out


def extract_docx():
    d = docx.Document(DOCX)
    sections, cur = [], {'heading': '(đầu tài liệu)', 'level': 0, 'text': []}
    for p in d.paragraphs:
        style = p.style.name if p.style is not None else ''
        if style.startswith('Heading') and p.text.strip():
            sections.append(cur)
            lvl = int(style.split()[-1]) if style.split()[-1].isdigit() else 1
            cur = {'heading': p.text.strip(), 'level': lvl, 'text': []}
        elif p.text.strip():
            cur['text'].append(' '.join(p.text.split()))
    sections.append(cur)
    tables = []
    for i, t in enumerate(d.tables):
        cells = [' | '.join(' '.join(c.text.split()) for c in r.cells) for r in t.rows]
        tables.append({'table': i + 1, 'rows': cells, 'hash': sha('\n'.join(cells))[:16]})
    for s in sections:
        s['hash'] = sha('\n'.join(s['text']))[:16]
    return sections, tables


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    RAW.mkdir(parents=True, exist_ok=True)
    sheets = extract_xlsx()
    for name, rows in sheets.items():
        (RAW / f'xlsx_{name}.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
    sections, tables = extract_docx()
    (RAW / 'docx_sections.json').write_text(json.dumps(sections, ensure_ascii=False, indent=1), encoding='utf-8')
    (RAW / 'docx_tables.json').write_text(json.dumps(tables, ensure_ascii=False, indent=1), encoding='utf-8')
    lock = {'docx': {'path': DOCX.relative_to(ROOT.parent).as_posix(), 'sha256': file_sha(DOCX)},   # relative to the repo root,
            'xlsx': {'path': XLSX.relative_to(ROOT.parent).as_posix(), 'sha256': file_sha(XLSX)},   # same on every clone
            'extracted': dt.datetime.now().isoformat(timespec='seconds'),
            'sheets': {n: len(r) for n, r in sheets.items()}, 'docx_sections': len(sections), 'docx_tables': len(tables)}
    LOCK.write_text(json.dumps(lock, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{len(sheets)} sheets, {sum(len(r) for r in sheets.values())} rows; docx {len(sections)} sections, {len(tables)} tables')
    print(f'SOURCE.lock: docx {lock["docx"]["sha256"][:16]}, xlsx {lock["xlsx"]["sha256"][:16]}')


if __name__ == '__main__':
    main()
