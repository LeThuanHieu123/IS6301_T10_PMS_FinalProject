"""Fill the AUTO section of each module brief (docs/modules/INC-*.md) from spec/ via tools/speclib.py (plan 3.6).
The hand-written part of a brief stays as is; only the text between the AUTO markers is replaced.
Every item shows the id that tests must reference (pytest markers br / ts / req).
Usage: python tools/gen_briefs.py [--check]
"""
import re
import sys

from speclib import ROOT, items

MOD = ROOT / 'docs' / 'modules'
START, END = '<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->', '<!-- AUTO:END -->'
TITLES = [('BR', 'Vế BR'), ('DR', 'Rule chỉ có trong docx'), ('TS', 'Bước TS'), ('TR', 'Chuyển status'),
          ('PM', 'Quyền (Role_Permission)'), ('VIS', 'Ai thấy gì (docx Bảng 3)'), ('MN', 'Menu theo role'),
          ('DB', 'Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)')]


def auto_section(inc, all_items):
    mine = [i for i in all_items if i['owner'] == inc]
    out = [START, '', f'### Spec mà {inc} sở hữu (sinh từ `spec/`; test phải gắn đúng ID)', '',
           f'Tổng: {len(mine)} mục. Gate G4 của {inc} cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate {inc}`).']
    for kind, title in TITLES:
        out += ['', f'**{title}**', '']
        rows = [i for i in mine if i['kind'] == kind]
        if not rows:
            out.append('- (không có)')
        for i in rows:
            extra = ''
            if i.get('given'):
                extra += f' _(Điều kiện đầu: {i["given"]})_'
            if i.get('note'):
                extra += f' _({i["note"]})_'
            out.append(f'- `{i["id"]}` {i["text"]}{extra}')
    out += ['', END]
    return '\n'.join(out)


def main():
    check = '--check' in sys.argv
    all_items = items()
    stale = []
    for p in sorted(MOD.glob('INC-*.md')):
        inc = 'INC-' + re.match(r'INC-0?(\d)', p.name).group(1)
        text = p.read_text(encoding='utf-8')
        if START not in text or END not in text:
            raise SystemExit(f'{p.name}: AUTO markers missing')
        new = text[:text.index(START)] + auto_section(inc, all_items) + text[text.index(END) + len(END):]
        if new != text:
            stale.append(p.name)
            if not check:
                p.write_text(new, encoding='utf-8')
    if check and stale:
        print('Briefs out of date: ' + ', '.join(stale))
        sys.exit(1)
    print('Briefs up to date' if check else f'Updated {len(stale)} brief(s)')


if __name__ == '__main__':
    main()
