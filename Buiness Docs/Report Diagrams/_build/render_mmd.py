"""Render .mmd (Mermaid) ra PNG bằng Playwright + Edge + mermaid@10.9.1 (CDN), cùng cách render.py làm với draw.io.
Tham số: chuỗi lọc tên file, scale. Dòng '%%' (ghi chú nguồn) được bỏ khi render."""
import sys, glob, os, pathlib
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__)) + '/..'
CFG = {'startOnLoad': False, 'theme': 'base', 'fontFamily': 'Helvetica, Arial, sans-serif',
       'themeVariables': {'fontSize': '16px', 'primaryColor': '#dae8fc', 'primaryBorderColor': '#6c8ebf',
                          'primaryTextColor': '#1a1a1a', 'lineColor': '#444444', 'actorBkg': '#dae8fc',
                          'actorBorder': '#6c8ebf', 'noteBkgColor': '#fff2cc', 'noteBorderColor': '#d6b656',
                          'labelBoxBkgColor': '#e1d5e7', 'labelBoxBorderColor': '#9673a6', 'loopTextColor': '#333333',
                          'activationBkgColor': '#e1d5e7', 'sequenceNumberColor': '#ffffff', 'signalColor': '#444444',
                          'signalTextColor': '#1a1a1a'},
       'sequence': {'mirrorActors': False, 'messageFontSize': 16, 'actorFontSize': 16, 'noteFontSize': 15,
                    'boxMargin': 8, 'messageMargin': 30, 'actorMargin': 150, 'wrap': True, 'width': 170}}
JS = '''async ([code, cfg]) => {
  mermaid.initialize(cfg);
  const {svg} = await mermaid.render('g' + Math.floor(Math.random() * 1e9), code);
  document.getElementById('d').innerHTML = svg;
  const s = document.querySelector('#d svg');
  const mw = parseFloat(s.style.maxWidth);
  if (mw) { s.setAttribute('width', mw); s.style.maxWidth = 'none'; }
  return mw;
}'''


def main():
    pat = sys.argv[1] if len(sys.argv) > 1 else ''
    scale = float(sys.argv[2]) if len(sys.argv) > 2 else 2
    files = [f for f in glob.glob(ROOT + '/*/*.mmd') if pat in f]
    with sync_playwright() as p:
        b = p.chromium.launch(channel='msedge')
        pg = b.new_page(device_scale_factor=scale, viewport={'width': 2400, 'height': 1400})
        pg.set_content('<!doctype html><html><head><meta charset="utf-8">'
                       '<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"></script>'
                       '<style>body{margin:0;background:#fff}#d{display:inline-block;padding:16px;background:#fff}</style>'
                       '</head><body><div id="d"></div></body></html>')
        pg.wait_for_function('window.mermaid !== undefined', timeout=60000)
        for f in files:
            code = '\n'.join(x for x in pathlib.Path(f).read_text(encoding='utf-8').split('\n') if not x.lstrip().startswith('%%'))
            pg.evaluate(JS, [code, CFG])
            pg.wait_for_timeout(500)
            out = f[:-4] + '.png'
            pg.locator('#d').screenshot(path=out)
            print('rendered', os.path.basename(out))
        b.close()


if __name__ == '__main__':
    main()
