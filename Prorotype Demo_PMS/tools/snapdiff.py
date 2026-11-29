"""Compare two snapshots, or a snapshot with the current folder (replaces git diff; plan 3.6).

Usage:
  python tools/snapdiff.py                 latest snapshot vs current folder, file list only
  python tools/snapdiff.py G4.1            snapshot whose name contains "G4.1" vs current
  python tools/snapdiff.py G3 G4.1 --diff  two snapshots, with unified diff of text files
  options: --diff  show unified diff;  --path backend/app  limit to a path prefix
"""
import argparse
import difflib
import sys

from snaplib import latest_snapshot, manifest_of_dir, manifest_of_zip, read_from, resolve


def manifest(src):
    return manifest_of_dir() if src == 'current' else manifest_of_zip(src)


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('a', nargs='?')
    ap.add_argument('b', nargs='?', default='current')
    ap.add_argument('--diff', action='store_true')
    ap.add_argument('--path', default='')
    args = ap.parse_args()
    a = resolve(args.a) if args.a else latest_snapshot()
    if a is None:
        raise SystemExit('No snapshot yet')
    b = resolve(args.b)
    ma, mb = manifest(a), manifest(b)
    keep = lambda k: k.startswith(args.path)
    added = sorted(k for k in mb.keys() - ma.keys() if keep(k))
    removed = sorted(k for k in ma.keys() - mb.keys() if keep(k))
    changed = sorted(k for k in ma.keys() & mb.keys() if ma[k] != mb[k] and keep(k))
    print(f'A = {a}\nB = {b}')
    print(f'Added {len(added)}, removed {len(removed)}, modified {len(changed)}')
    for tag, items in (('A', added), ('D', removed), ('M', changed)):
        for k in items:
            print(f'  {tag} {k}')
    if args.diff:
        for k in added + changed + removed:
            old, new = read_from(a, k), read_from(b, k)
            try:
                ol = old.decode('utf-8').splitlines(keepends=True) if old else []
                nl = new.decode('utf-8').splitlines(keepends=True) if new else []
            except UnicodeDecodeError:
                print(f'--- {k}: binary file changed')
                continue
            sys.stdout.writelines(difflib.unified_diff(ol, nl, f'A/{k}', f'B/{k}'))


if __name__ == '__main__':
    main()
