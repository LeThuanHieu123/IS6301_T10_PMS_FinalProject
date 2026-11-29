"""Shared helpers for snapshots (the prototype does not use git; see plan 3.6)."""
import hashlib
import json
import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAP_DIR = Path(os.environ.get('PMS_DEVTOOLS', r'D:\DevTools')) / 'snapshots'

EXCLUDE_DIRS = {'node_modules', '.venv', 'venv', '__pycache__', '.pytest_cache', '.mypy_cache',
                '.ruff_cache', 'dist', 'build', 'test-results', 'playwright-report', 'coverage', '.vite'}
EXCLUDE_SUFFIXES = {'.pyc', '.pyo', '.log', '.tsbuildinfo'}
EXCLUDE_FILES = {'.env'}          # secrets never go into a snapshot


def iter_files(root: Path = ROOT):
    for p in sorted(root.rglob('*')):
        rel = p.relative_to(root)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if p.is_file() and p.suffix not in EXCLUDE_SUFFIXES and p.name not in EXCLUDE_FILES:
            yield rel.as_posix(), p


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def manifest_of_dir(root: Path = ROOT) -> dict:
    return {rel: sha256_bytes(p.read_bytes()) for rel, p in iter_files(root)}


def manifest_of_zip(zpath: Path) -> dict:
    with zipfile.ZipFile(zpath) as z:
        return json.loads(z.read('manifest.json').decode('utf-8'))['files']


def read_from(source, rel: str):
    """source is a zip Path or the string 'current'. Returns bytes or None."""
    if source == 'current':
        p = ROOT / rel
        return p.read_bytes() if p.exists() else None
    with zipfile.ZipFile(source) as z:
        try:
            return z.read('src/' + rel)
        except KeyError:
            return None


def resolve(ref: str | None):
    """'current', a zip path, or a name fragment matched against snapshot file names (latest wins)."""
    if ref in (None, 'current'):
        return 'current'
    p = Path(ref)
    if p.suffix == '.zip' and p.exists():
        return p
    hits = sorted(SNAP_DIR.glob(f'*{ref}*.zip'))
    if not hits:
        raise SystemExit(f'No snapshot matches "{ref}" in {SNAP_DIR}')
    return hits[-1]


def latest_snapshot():
    hits = sorted(SNAP_DIR.glob('*.zip'))
    return hits[-1] if hits else None
