"""Helpers of the comment E2E tests (CR-026): the endpoint takes a form (text, kpi_code, parent_id, files; BR-16.7), so a comment
is sent as multipart/form-data. `say` answers with the whole Mid-Year block, like the page gets it."""
import json
import urllib.request
import uuid

from conftest import API, token


def post_form(path: str, tok: str, fields: dict, files: list[tuple[str, str, bytes]] | tuple = ()) -> dict:
    """POST a form: `fields` (a None value is left out) and `files` as (file name, mime type, bytes), all under the field "files"."""
    boundary = uuid.uuid4().hex
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items() if v is not None]
    for name, mime, data in files:
        head = f'--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="{name}"\r\nContent-Type: {mime}\r\n\r\n'
        parts.append(head.encode() + data + b'\r\n')
    parts.append(f'--{boundary}--\r\n'.encode())
    req = urllib.request.Request(API + path, method='POST', data=b''.join(parts),
                                 headers={'Content-Type': f'multipart/form-data; boundary={boundary}', 'Authorization': f'Bearer {tok}'})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def say(emp: str, gs: str, text: str, kpi: str | None = None, parent: int | None = None, files: list[tuple[str, str, bytes]] | tuple = ()) -> dict:
    return post_form(f'/api/goal-sheets/{gs}/comments', token(emp), {'text': text, 'kpi_code': kpi, 'parent_id': parent}, files)


def walk(comments: list[dict]):
    """Every comment of a tree, parents before their replies."""
    for c in comments:
        yield c
        yield from walk(c['replies'])


def newest_id(block: dict) -> int:
    """The id of the comment written last in a block (ids grow with time)."""
    everything = list(walk(block['comments'])) + [c for k in block['kras'] for p in k['kpis'] for c in walk(p['comments'])]
    return max(c['id'] for c in everything)
