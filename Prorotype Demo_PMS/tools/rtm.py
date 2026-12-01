"""Requirements traceability matrix (plan 3.3): every spec item (BR part, TS step, DR rule, permission row, Bảng 3 row,
status transition; see tools/speclib.py) -> owner -> tests. Writes docs/RTM.md.

Tests declare coverage with pytest markers, e.g.
    @pytest.mark.br("BR-39.4", "BR-39.5")   @pytest.mark.ts("TS-27.1")   @pytest.mark.req("PM-07@INC-7", "TR-goal_sheet.submit_goal>goal_submitted")
Usage: python tools/rtm.py [--gate INC-x] [--check]
  --gate INC-x: exit 1 unless every item owned by INC-x has a test
  --check: do not write; exit 1 if docs/RTM.md is out of date

A test file whose module carries `pytestmark = pytest.mark.xfail(...)` (a test oracle written before the code, e.g. INC-8
phase 1) is skipped: pytest counts an xfail as a success, so its markers would make a gate look covered while the code is
missing or wrong (review G4.8 lượt 0 F3). Its markers count once the code lands and the mark is removed.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

from speclib import ROOT, items

TEST_DIRS = [ROOT / 'backend' / 'tests', ROOT / 'e2e']
MARK = re.compile(r'mark\.(br|ts|req)\(([^)]*)\)')
XFAIL_MODULE = re.compile(r'^pytestmark\s*=\s*pytest\.mark\.xfail\b', re.MULTILINE)
OWNER_OF_FILE = re.compile(r'test_(p\d|inc\d)_')   # test_p3_*.py -> P3, test_inc1_*.py -> INC-1 (G3 finding 2)


def owner_of(path: Path) -> str | None:
    m = OWNER_OF_FILE.match(path.name)
    if not m:
        return None
    tag = m.group(1)
    return tag.upper() if tag.startswith('p') else f'INC-{tag[3:]}'
QUOTED = re.compile(r'["\']([^"\']+)["\']')


def scan_tests():
    """{item id: {(file, owner of file)}}."""
    cov = defaultdict(set)
    for d in TEST_DIRS:
        if d.exists():
            for p in d.rglob('test_*.py'):
                text = p.read_text(encoding='utf-8')
                if XFAIL_MODULE.search(text):
                    continue
                for m in MARK.finditer(text):
                    for i in QUOTED.findall(m.group(2)):
                        cov[i].add((p.relative_to(ROOT).as_posix(), owner_of(p)))
    return cov


def main():
    its = items()
    raw = scan_tests()
    owner_by_id = {i['id']: i['owner'] for i in its}
    misplaced = sorted(f'{i} in {f}' for i, fs in raw.items() for f, o in fs if i in owner_by_id and o != owner_by_id[i])
    cov = {i: {f for f, o in fs if o == owner_by_id.get(i)} for i, fs in raw.items()}
    known = {i['id'] for i in its}
    unknown = sorted(set(cov) - known)
    by_owner = defaultdict(lambda: [0, 0])
    lines = ['| ID | Owner | Nội dung | Test |', '|---|---|---|---|']
    for i in its:
        tests = sorted(cov.get(i['id'], []))
        by_owner[i['owner']][0] += 1
        by_owner[i['owner']][1] += bool(tests)
        text = i['text'].replace('|', '/')[:100]
        lines.append(f'| {i["id"]} | {i["owner"]} | {text} | {", ".join(tests) or "-"} |')
    summary = ['# RTM (sinh bởi tools/rtm.py, không sửa tay)', '', '## Độ phủ theo owner', '', '| Owner | Có test / tổng |', '|---|---|']
    summary += [f'| {o} | {c} / {t} |' for o, (t, c) in sorted(by_owner.items())]
    if unknown:
        summary += ['', '**Test tham chiếu ID không có trong spec:** ' + ', '.join(unknown)]
    if misplaced:
        summary += ['', '**Marker nằm ngoài file của owner (không tính):** ' + ', '.join(misplaced)]
    text = '\n'.join(summary + ['', '## Chi tiết', ''] + lines) + '\n'
    target = ROOT / 'docs' / 'RTM.md'
    if '--check' in sys.argv:
        if not target.exists() or target.read_text(encoding='utf-8') != text:
            print('docs/RTM.md out of date: run python tools/rtm.py')
            sys.exit(1)
    else:
        target.write_text(text, encoding='utf-8')
    print('RTM: ' + ', '.join(f'{o} {c}/{t}' for o, (t, c) in sorted(by_owner.items())))
    if '--gate' in sys.argv:
        inc = sys.argv[sys.argv.index('--gate') + 1]
        missing = [i['id'] for i in its if i['owner'] == inc and not cov.get(i['id'])]
        if missing or unknown or misplaced:
            print(f'GATE {inc} RTM FAIL: no test for ' + ', '.join(missing) + (f'; unknown ids {unknown}' if unknown else '')
                  + (f'; misplaced markers {misplaced}' if misplaced else ''))
            sys.exit(1)
        print(f'GATE {inc} RTM OK')


if __name__ == '__main__':
    main()
