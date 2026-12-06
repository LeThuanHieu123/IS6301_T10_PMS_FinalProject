"""Write the same scoped tables to an Excel workbook (Office Open XML)."""
import re
from decimal import Decimal
from io import BytesIO
from xml.etree.ElementTree import Element, SubElement, tostring
from zipfile import ZIP_DEFLATED, ZipFile

MIME = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
SHEET_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml'
MAIN = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
DOC_REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
TYPES = 'http://schemas.openxmlformats.org/package/2006/content-types'
INVALID_XML = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]')


def _xml(root):
    return tostring(root, encoding='utf-8', xml_declaration=True)


def _column(index):
    letters = ''
    while index:
        index, remainder = divmod(index - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def _cell(row, address, value):
    if value is None:
        return
    if isinstance(value, bool):
        SubElement(SubElement(row, 'c', r=address, t='b'), 'v').text = str(int(value))
    elif isinstance(value, (int, Decimal, float)):
        SubElement(SubElement(row, 'c', r=address), 'v').text = str(value)
    else:
        inline = SubElement(SubElement(row, 'c', r=address, t='inlineStr'), 'is')
        SubElement(inline, 't', {'xml:space': 'preserve'}).text = INVALID_XML.sub('', str(value))


def _worksheet(table):
    root = Element('worksheet', xmlns=MAIN)
    data = SubElement(root, 'sheetData')
    for i, values in enumerate(([table['title']], table['columns'], *table['rows']), 1):
        row = SubElement(data, 'row', r=str(i))
        for j, value in enumerate(values, 1):
            _cell(row, f'{_column(j)}{i}', value)
    return _xml(root)


def workbook(tables):
    buf = BytesIO()
    types = Element('Types', xmlns=TYPES)
    SubElement(types, 'Default', Extension='rels', ContentType='application/vnd.openxmlformats-package.relationships+xml')
    SubElement(types, 'Default', Extension='xml', ContentType='application/xml')
    SubElement(types, 'Override', PartName='/xl/workbook.xml', ContentType=f'{SHEET_TYPE}.sheet.main+xml')
    root_links = Element('Relationships', xmlns=REL)
    SubElement(root_links, 'Relationship', Id='rId1', Type=f'{DOC_REL}/officeDocument', Target='xl/workbook.xml')
    wb = Element('workbook', {'xmlns': MAIN, 'xmlns:r': DOC_REL})
    sheets = SubElement(wb, 'sheets')
    links = Element('Relationships', xmlns=REL)
    with ZipFile(buf, 'w', ZIP_DEFLATED) as z:
        for i, table in enumerate(tables, 1):
            path, ref = f'worksheets/sheet{i}.xml', f'rId{i}'
            SubElement(sheets, 'sheet', {'name': f'Bảng {i}', 'sheetId': str(i), 'r:id': ref})
            SubElement(links, 'Relationship', Id=ref, Type=f'{DOC_REL}/worksheet', Target=path)
            SubElement(types, 'Override', PartName=f'/xl/{path}', ContentType=f'{SHEET_TYPE}.worksheet+xml')
            z.writestr(f'xl/{path}', _worksheet(table))
        z.writestr('[Content_Types].xml', _xml(types))
        z.writestr('_rels/.rels', _xml(root_links))
        z.writestr('xl/workbook.xml', _xml(wb))
        z.writestr('xl/_rels/workbook.xml.rels', _xml(links))
    return buf.getvalue()
