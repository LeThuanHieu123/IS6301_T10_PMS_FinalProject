"""Snapshot the project source into D:\\DevTools\\snapshots (replaces git tags; plan 3.6).

Usage: python scripts/snapshot.py <name>      e.g. G0, G4.1, before-CR-003
"""
import datetime as dt
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from snaplib import ROOT, SNAP_DIR, iter_files, sha256_bytes  # noqa: E402


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r'[A-Za-z0-9._-]+', sys.argv[1]):
        raise SystemExit('Usage: python scripts/snapshot.py <name>  (letters, digits, . _ -)')
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime('%Y%m%d-%H%M%S')
    out = SNAP_DIR / f'{stamp}_{sys.argv[1]}.zip'
    files = {}
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for rel, p in iter_files(ROOT):
            data = p.read_bytes()
            files[rel] = sha256_bytes(data)
            z.writestr('src/' + rel, data)
        meta = {'name': sys.argv[1], 'created': dt.datetime.now().isoformat(timespec='seconds'),
                'root': str(ROOT), 'files': files}
        z.writestr('manifest.json', json.dumps(meta, ensure_ascii=False, indent=1))
    print(f'Snapshot {out} ({len(files)} files, {out.stat().st_size / 1024:.0f} KB)')


if __name__ == '__main__':
    main()
