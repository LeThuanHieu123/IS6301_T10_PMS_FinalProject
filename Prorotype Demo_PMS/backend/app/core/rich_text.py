"""Mô tả / Ghi chú có định dạng (CR-015 mục 4, decision 0015 B4). The editor of the screen sends a little HTML; only
paragraphs, line breaks, bold, italic, underline, bullet and numbered lists are kept, with no attributes. Every other
tag is dropped (its text stays; script and style lose their text too). The limit of a field counts the letters the
reader sees, not the markup: "<p><strong>Đạt</strong> 80%</p>" is 7 letters. Text without tags (from the xlsx) is kept."""
import re
from html import escape
from html.parser import HTMLParser

KEEP = {'p', 'br', 'strong', 'em', 'u', 'ul', 'ol', 'li'}
SAME = {'b': 'strong', 'i': 'em'}
SKIP = {'script', 'style'}
BLOCK = {'p', 'li', 'br', 'ul', 'ol', 'div'}


class _Clean(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.text: list[str] = []
        self.open: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
            return
        if tag in BLOCK:
            self.text.append(' ')
        tag = SAME.get(tag, tag)
        if self.skip or tag not in KEEP:
            return
        if tag == 'br':
            self.out.append('<br>')
            return
        if tag in ('li', 'p') and self.open and self.open[-1] == tag:
            self.handle_endtag(tag)               # <li>a<li>b: the second item closes the first, as in a browser
        self.out.append(f'<{tag}>')
        self.open.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if SAME.get(tag, tag) in KEEP - {'br'} and self.open and self.open[-1] == SAME.get(tag, tag):
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
            return
        if tag in BLOCK:
            self.text.append(' ')
        tag = SAME.get(tag, tag)
        if tag not in self.open:
            return
        while self.open:
            last = self.open.pop()
            self.out.append(f'</{last}>')
            if last == tag:
                break

    def handle_data(self, data):
        if self.skip:
            return
        self.out.append(escape(data, quote=False))
        self.text.append(data)

    def result(self) -> tuple[str, str]:
        while self.open:
            self.out.append(f'</{self.open.pop()}>')
        return ''.join(self.out), ' '.join(''.join(self.text).split())


def _parse(value: str) -> tuple[str, str]:
    p = _Clean()
    p.feed(value)
    p.close()
    return p.result()


def plain(value: str | None) -> str:
    """The letters a reader sees (spaces squeezed), for limits, search and short cells."""
    return _parse(value)[1] if value else ''


def clean(value: str | None) -> str | None:
    """What is stored: allowed tags only; None when there are no letters (only empty paragraphs)."""
    if not value or not plain(value):
        return None
    if '<' not in value:
        return value.strip()
    return re.sub(r'<p>(?:<br>)?</p>', '', _parse(value)[0])     # the empty paragraph an editor leaves at the end


def error(value: str | None, limit: int, label: str, required: bool = False) -> str | None:
    """Message under the field, or None. Example: error('<p></p>', 500, 'Mô tả', True) -> 'Mô tả bắt buộc'."""
    n = len(plain(value))
    if required and n == 0:
        return f'{label} bắt buộc'
    if n > limit:
        return f'{label} tối đa {limit:,} ký tự (đang {n:,})'.replace(',', '.')
    return None
