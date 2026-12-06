"""Chuyển erd/*.dbml sang Mermaid erDiagram (erd/*.mmd) để render PNG khi chưa xuất được ở dbdiagram.io.
Chạy: python dbml2mmd.py ../erd ; rồi python render_mmd.py PMS_ 1.2 (render_mmd đọc mọi thư mục con).
Giữ đúng tên bảng, tên cột, kiểu, khóa và quan hệ của DBML; bỏ Note (dbdiagram.io cũng không in Note lên ảnh)."""
import re
import sys
import pathlib

COL = re.compile(r'^\s+("?[\w]+"?)\s+([\w]+(?:\([\d, ]+\))?)\s*(\[(.*)\])?\s*$')
REF = re.compile(r'^Ref:\s*(\w+)\.(\w+|\([\w, ]+\))\s*([<>-])\s*(\w+)\.(\w+|\([\w, ]+\))')


def convert(src: pathlib.Path) -> str:
    tables, refs, cur = {}, [], None
    nullable = {}
    in_idx = False
    for raw in src.read_text(encoding='utf-8').splitlines():
        line = raw.split('//')[0].rstrip() if not raw.strip().startswith("Note") else raw
        m = re.match(r'^Table\s+(\w+)', line)
        if m:
            cur = m.group(1)
            tables[cur] = []
            continue
        if cur and re.match(r'^\s+indexes\s*\{', line):
            in_idx = True
            continue
        if cur and in_idx:
            if line.strip() == '}':
                in_idx = False
            else:
                k = re.match(r'^\s+\(([\w, ]+)\)\s*\[.*pk', line)
                for name in (k.group(1).split(',') if k else []):
                    for col in tables[cur]:
                        if col[0] == name.strip() and 'PK' not in col[2]:
                            col[2].insert(0, 'PK')
                            nullable[(cur, col[0])] = False
            continue
        if cur and line.strip() == '}':
            cur = None
            continue
        if cur:
            if re.match(r'^\s+Note', line) or not line.strip():
                continue
            c = COL.match(line)
            if c:
                name, typ, attrs = c.group(1).strip('"'), c.group(2), c.group(4) or ''
                keys = ['PK'] if re.search(r'\bpk\b', attrs) else []
                tables[cur].append([name, typ.replace(' ', '').replace(',', '_'), keys])  # Mermaid không nhận dấu phẩy trong kiểu
                nullable[(cur, name)] = 'not null' not in attrs and 'pk' not in attrs
            continue
        r = REF.match(line)
        if r:
            refs.append(r.groups())
    out = ['erDiagram']
    many_one = []
    for a, ac, op, b, bc in refs:
        if op == '<':
            a, ac, b, bc = b, bc, a, ac
        many_one.append((a, ac, b, bc, op == '-'))
        for name in ac.strip('()').split(','):          # khóa ghép: a.(x, y)
            for col in tables.get(a, []):
                if col[0] == name.strip() and 'FK' not in col[2]:
                    col[2].append('FK')
    for t, cols in tables.items():
        out.append(f'    {t} {{')
        for name, typ, keys in cols:
            out.append(f'        {typ} {name}' + (f' {",".join(keys)}' if keys else ''))
        out.append('    }')
    for a, ac, b, bc, one in many_one:
        left = '|o' if any(nullable.get((a, n.strip()), False) for n in ac.strip('()').split(',')) else '||'
        right = '||' if one else 'o{'
        out.append(f'    {b} {left}--{right} {a} : "{ac.strip("()")}"')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    d = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    for f in sorted(d.glob('*.dbml')):
        text = convert(f)
        f.with_suffix('.mmd').write_bytes(text.encode('utf-8'))
        print(f.name, '->', f.with_suffix('.mmd').name, text.count(' {\n'), 'bảng')
