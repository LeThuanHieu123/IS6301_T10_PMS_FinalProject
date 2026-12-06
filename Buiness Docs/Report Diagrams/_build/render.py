"""Render .drawio -> PNG bằng Playwright + Edge (channel msedge) + thư viện draw.io (viewer-static.min.js từ CDN).
Không cần cài draw.io desktop, không phụ thuộc đường dẫn máy cá nhân.

Dùng: from render import render_many; render_many([(src.drawio, out.png), ...], scale=1.6)
Cần: pip install playwright; Edge có sẵn trên Windows (không cần `playwright install`).
Trang được phục vụ ở một origin giả (http://render.local) để script draw.io nạp như trang thường; hình dựng bằng lớp
Graph của draw.io (cùng bộ vẽ với app), rồi chụp khung chứa hình."""
import os
import pathlib
from playwright.sync_api import sync_playwright

VIEWER = 'https://viewer.diagrams.net/js/viewer-static.min.js'
PAGE = ('<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#fff}'
        '#d{display:inline-block;padding:12px;background:#fff}</style>'
        f'<script src="{VIEWER}"></script></head><body><div id="d"></div></body></html>')
JS = '''(xml) => {
  const host = document.getElementById('d');
  host.innerHTML = '';
  const c = document.createElement('div');
  c.style.position = 'relative';
  c.style.overflow = 'hidden';
  host.appendChild(c);
  const g = new Graph(c);
  g.setEnabled(false);
  g.foldingEnabled = false;
  const node = mxUtils.parseXml(xml).documentElement.getElementsByTagName('mxGraphModel')[0];
  new mxCodec(node.ownerDocument).decode(node, g.getModel());
  const b = g.getGraphBounds();
  g.view.setTranslate(-b.x + 8, -b.y + 8);
  c.style.width = Math.ceil(b.width + 16) + 'px';
  c.style.height = Math.ceil(b.height + 16) + 'px';
  return [Math.round(b.width), Math.round(b.height)];
}'''


def render_many(pairs, scale=1.6):
    pairs = list(pairs)
    if not pairs:
        print('không có file nào')
        return
    with sync_playwright() as p:
        b = p.chromium.launch(channel='msedge')
        pg = b.new_page(device_scale_factor=scale, viewport={'width': 3600, 'height': 2400})
        pg.route('http://render.local/**', lambda r: r.fulfill(body=PAGE, content_type='text/html; charset=utf-8'))
        pg.goto('http://render.local/index.html')
        pg.wait_for_function('window.Graph !== undefined && window.mxCodec !== undefined', timeout=90000)
        for src, out in pairs:
            xml = pathlib.Path(src).read_text(encoding='utf-8')
            size = pg.evaluate(JS, xml)
            pg.wait_for_timeout(400)
            pg.locator('#d').screenshot(path=out)
            print('rendered', os.path.basename(out), size)
        b.close()
