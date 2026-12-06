"""Bộ dựng draw.io nhỏ cho hình báo cáo PMS: đặt tọa độ tuyệt đối, tự vẽ đường gấp khúc (không để draw.io tự chọn đường),
rồi tự soát: đường cắt qua hình, hai đường cắt / chồng nhau, nhãn đè hình / đè đường / đè nhau, chữ tràn khỏi hình,
đoạn đường chạy dọc biên lane. Style cùng họ với Buiness Docs/drawio/SP*.drawio.

Dùng: d = D('Tên'); d.task(...); d.flow(...); d.check(); d.save(path)."""
import math
import html

FS = 14  # cỡ chữ mặc định cho slide
EDGE = 'html=1;endArrow=block;endFill=1;endSize=8;strokeColor=#444444;strokeWidth=1.5;rounded=1;edgeStyle=none;'
LOOP = 'html=1;endArrow=block;endFill=1;endSize=8;strokeColor=#d79b00;strokeWidth=2.5;rounded=1;edgeStyle=none;'
LANE_FILL = ['#f4f7fb', '#fbf8f1', '#f3f9f3', '#f8f4fb', '#fbf4f4']
ACTOR_FILL = {'CORPORATE HR': '#f4f7fb', 'CAMPUS HR': '#fbf8f1', 'EMPLOYEE': '#f3f9f3', 'L1 MANAGER': '#fbf4f4',
              'SYSTEM': '#f7f3fa'}


def esc(s):
    return html.escape(s, quote=True)


class V:
    def __init__(self, id, x, y, w, h, text, style, kind, obstacle=True, fs=FS, pad=8):
        self.id, self.x, self.y, self.w, self.h = id, x, y, w, h
        self.text, self.style, self.kind, self.obstacle, self.fs, self.pad = text, style, kind, obstacle, fs, pad

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def at(self, fx, fy):
        return (self.x + fx * self.w, self.y + fy * self.h)

    def inside(self, px, py, m=0):
        if self.kind in ('ellipse', 'start', 'end', 'uc'):
            a, b = self.w / 2 + m, self.h / 2 + m
            return ((px - self.cx) / a) ** 2 + ((py - self.cy) / b) ** 2 < 1
        if self.kind == 'gw':
            return abs(px - self.cx) / (self.w / 2 + m) + abs(py - self.cy) / (self.h / 2 + m) < 1
        return self.x - m < px < self.x + self.w + m and self.y - m < py < self.y + self.h + m


class D:
    def __init__(self, name, fs=FS):
        self.name, self.fs = name, fs
        self.vs, self.es, self.lanes, self.labels = {}, [], [], []
        self.top = []        # cell không soát, vẽ trên cùng (vạch trong hình)
        self.extra = []      # (id, xml) cell không soát (đường kẻ chú giải...)

    # ---------- hình ----------
    def add(self, v):
        assert v.id not in self.vs, v.id
        self.vs[v.id] = v
        return v

    def title(self, x, y, w, text, fs=22):
        return self.add(V('title', x, y, w, 40, text, f'text;html=1;align=left;verticalAlign=middle;fontSize={fs};fontStyle=1;',
                          'text', obstacle=True, fs=fs))

    def text(self, id, x, y, w, h, text, fs=12, align='left', italic=False, color='#555555', obstacle=True, bold=False):
        st = (f'text;html=1;align={align};verticalAlign=middle;whiteSpace=wrap;fontSize={fs};fontColor={color};'
              + ('fontStyle=2;' if italic else 'fontStyle=1;' if bold else ''))
        return self.add(V(id, x, y, w, h, text, st, 'text', obstacle, fs, pad=0))

    def task(self, id, x, y, w, h, text, sys=False, fs=None):
        fill, stroke = ('#e1d5e7', '#9673a6') if sys else ('#dae8fc', '#6c8ebf')
        t = ('&#9881; ' if sys else '') + text
        return self.add(V(id, x, y, w, h, t, f'rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};'
                          f'fontSize={fs or self.fs};arcSize=14;spacing=6;', 'rect', fs=fs or self.fs))

    def gw(self, id, cx, cy, s=48, mark='X'):
        return self.add(V(id, cx - s / 2, cy - s / 2, s, s, mark, 'rhombus;html=1;fillColor=#fff2cc;strokeColor=#d6b656;'
                          'fontSize=18;fontStyle=1;', 'gw', fs=18))

    def start(self, id, cx, cy, label='START', r=20):
        return self.add(V(id, cx - r, cy - r, 2 * r, 2 * r, label, 'ellipse;html=1;fillColor=#d5e8d4;strokeColor=#82b366;'
                          'strokeWidth=2;labelPosition=right;verticalLabelPosition=middle;align=left;spacingLeft=6;fontSize=13;',
                          'start', fs=13))

    def end(self, id, cx, cy, label='END', r=20):
        return self.add(V(id, cx - r, cy - r, 2 * r, 2 * r, label, 'ellipse;html=1;fillColor=#f8cecc;strokeColor=#b85450;'
                          'strokeWidth=4;labelPosition=right;verticalLabelPosition=middle;align=left;spacingLeft=6;fontSize=13;',
                          'end', fs=13))

    def note(self, id, x, y, w, h, text, fs=12):
        return self.add(V(id, x, y, w, h, text, 'shape=note;whiteSpace=wrap;html=1;size=12;fillColor=#fff2cc;strokeColor=#d6b656;'
                          f'fontSize={fs};align=left;verticalAlign=top;spacingLeft=8;spacingRight=6;spacingTop=4;', 'rect', fs=fs))

    def store(self, id, x, y, w, h, text, fs=12):
        return self.add(V(id, x, y, w, h, text, 'shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=8;fillColor=#f5f5f5;'
                          f'strokeColor=#666666;fontSize={fs};', 'rect', fs=fs))

    def lane(self, id, x, y, w, h, text, i):
        fill = ACTOR_FILL.get(text.split(' (')[0], LANE_FILL[i % len(LANE_FILL)])
        self.lanes.append(V(id, x, y, w, h, text, f'swimlane;startSize=36;horizontal=1;html=1;fillColor=#e6e6e6;'
                            f'swimlaneFillColor={fill};strokeColor=#999999;fontSize=15;fontStyle=1;',
                            'lane', obstacle=False))

    def hlane(self, id, x, y, w, h, text, i):
        """Lane nằm ngang (header bên trái). Màu nền cố định theo actor để mọi hình đồng bộ."""
        fill = ACTOR_FILL.get(text.split(' (')[0], LANE_FILL[i % len(LANE_FILL)])
        self.lanes.append(V(id, x, y, w, h, text, f'swimlane;startSize=40;horizontal=0;html=1;fillColor=#e6e6e6;'
                            f'swimlaneFillColor={fill};strokeColor=#999999;fontSize=14;fontStyle=1;',
                            'hlane', obstacle=False))

    def fork(self, id, cx, cy, h=90, w=8):
        """Thanh fork / join (đen) của activity diagram (luồng dọc: truyền w lớn, h = 8)."""
        return self.add(V(id, cx - w / 2, cy - h / 2, w, h, '', 'rounded=0;html=1;fillColor=#333333;strokeColor=#333333;',
                          'bar', fs=10))

    # ---------- use case ----------
    def actor(self, id, cx, y, text, w=44, h=76, fs=15):
        v = self.add(V(id, cx - w / 2, y, w, h, text, 'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;'
                       f'outlineConnect=0;fontSize={fs};fontStyle=1;strokeWidth=1.5;fillColor=#ffffff;strokeColor=#333333;',
                       'actor', fs=fs))
        lw = max(w, len(text) * fs * 0.62)
        self.labels.append(('lbl_' + id, (cx - lw / 2, y + h, lw, fs * 1.6), None))   # nhãn dưới actor là vật cản
        return v

    def uc(self, id, cx, cy, w, h, text, fs=None, fill='#dae8fc', stroke='#6c8ebf'):
        return self.add(V(id, cx - w / 2, cy - h / 2, w, h, text, f'ellipse;whiteSpace=wrap;html=1;fillColor={fill};'
                          f'strokeColor={stroke};fontSize={fs or self.fs};spacing=10;', 'uc', fs=fs or self.fs, pad=w * 0.16))

    def boundary(self, id, x, y, w, h, text):
        self.lanes.append(V(id, x, y, w, h, text, 'rounded=0;whiteSpace=wrap;html=1;fillColor=#fcfcfc;strokeColor=#666666;'
                            'strokeWidth=1.5;verticalAlign=top;align=center;fontSize=17;fontStyle=1;spacingTop=8;', 'boundary',
                            obstacle=False))

    def pkg(self, id, x, y, w, h, text, fill='#f4f7fb', stroke='#999999', fs=13):
        self.lanes.append(V(id, x, y, w, h, text, f'rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};'
                            f'dashed=1;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontSize={fs};fontStyle=1;'
                            f'fontColor=#555555;', 'pkg', obstacle=False))

    # ---------- đường ----------
    def flow(self, id, src, tgt, exit=(0.5, 1), entry=(0.5, 0), via=(), style=EDGE, label=None, lpos=None, lcolor='#333333',
             lw=None, orth=True, extra_style=''):
        """via: waypoints [(x,y)...]; label đặt ở lpos=(x,y) góc trái trên (hộp nhãn là vật cản cho đường khác)."""
        s, t = self.vs[src], self.vs[tgt]
        p0, p1 = s.at(*exit), t.at(*entry)
        pts = [p0] + [tuple(p) for p in via] + [p1]
        self.es.append(dict(id=id, src=src, tgt=tgt, pts=pts, style=style + extra_style +
                            f'exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;exitPerimeter=0;'
                            f'entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;entryPerimeter=0;', via=list(via),
                            orth=orth, straight=False))
        if label:
            w = lw or (len(label) * 12 * 0.56 + 10)
            self.labels.append((id + '_lbl', (lpos[0], lpos[1], w, 18), (label, lcolor)))

    def link(self, id, src, tgt, style, label=None, lpos=None, lw=None, lcolor='#555555'):
        """Đường thẳng tâm - tâm (use case): draw.io tự cắt ở biên hình."""
        s, t = self.vs[src], self.vs[tgt]
        self.es.append(dict(id=id, src=src, tgt=tgt, pts=[(s.cx, s.cy), (t.cx, t.cy)], style=style, via=[], orth=False,
                            straight=True))
        if label:
            w = lw or (len(label) * 12 * 0.56 + 10)
            self.labels.append((id + '_lbl', (lpos[0], lpos[1], w, 18), (label, lcolor)))

    def legend_line(self, id, x, y, w, color='#d79b00', width=3, dashed=False):
        self.extra.append(f'<mxCell id="{id}" value="" style="endArrow=none;html=1;strokeColor={color};strokeWidth={width};'
                          f'{"dashed=1;" if dashed else ""}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                          f'<mxPoint x="{x}" y="{y}" as="sourcePoint"/><mxPoint x="{x + w}" y="{y}" as="targetPoint"/>'
                          f'</mxGeometry></mxCell>')

    # ---------- soát ----------
    def _segs(self, e):
        pts = e['pts']
        segs = list(zip(pts, pts[1:]))
        if e['straight']:   # bỏ phần nằm trong hình nguồn / đích
            s, t = self.vs[e['src']], self.vs[e['tgt']]
            (x0, y0), (x1, y1) = segs[0]
            n = 400
            ins = [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n + 1)]
            outs = [p for p in ins if not s.inside(*p, m=1) and not t.inside(*p, m=1)]
            segs = [(outs[0], outs[-1])] if outs else []
        return segs

    def check(self):
        errs = []
        lab_boxes = [(n, b) for n, b, _ in self.labels]
        # chữ tràn
        for v in self.vs.values():
            if v.kind in ('rect', 'uc') and v.text:
                plain = v.text.replace('<br>', '\n').replace('&#9881; ', '⚙ ')
                import re
                plain = re.sub('<[^>]+>', '', plain)
                avail = v.w - 2 * v.pad
                lines = 0
                for part in plain.split('\n'):
                    words, cur = part.split(' '), 0
                    lines += 1
                    for wd in words:
                        ww = len(wd) * v.fs * 0.56
                        if cur and cur + v.fs * 0.28 + ww > avail:
                            lines += 1
                            cur = ww
                        else:
                            cur += (v.fs * 0.28 if cur else 0) + ww
                need = lines * v.fs * 1.25 + (8 if v.kind == 'rect' else v.h * 0.18)
                if need > v.h:
                    errs.append(f'chữ tràn: {v.id} cần {need:.0f}px cao, có {v.h}')
        # đầu mũi tên: đoạn cuối phải đủ dài để mũi tên nằm ngoài hình đích, rõ hướng vào cạnh
        for e in self.es:
            if not e['straight'] and 'endArrow=none' not in e['style']:
                a, b = e['pts'][-2], e['pts'][-1]
                if math.dist(a, b) < 22:
                    errs.append(f'đoạn cuối trước mũi tên quá ngắn: {e["id"]} ({math.dist(a, b):.0f}px)')
        # đường cắt hình
        for e in self.es:
            for (a, b) in self._segs(e):
                if e['orth'] and not e['straight'] and abs(a[0] - b[0]) > 0.5 and abs(a[1] - b[1]) > 0.5:
                    errs.append(f'đường xiên: {e["id"]} {a}->{b}')
                L = math.dist(a, b)
                n = max(2, int(L / 2))
                for v in self.vs.values():
                    if not v.obstacle:
                        continue
                    own = v.id in (e['src'], e['tgt'])
                    for k in range(1, n):
                        px, py = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                        if own:
                            if v.inside(px, py, m=-3):
                                errs.append(f'đường {e["id"]} đi xuyên hình của chính nó {v.id}')
                                break
                        elif v.inside(px, py, m=6):
                            errs.append(f'đường {e["id"]} cắt hình {v.id}')
                            break
                for name, (lx, ly, lw, lh) in lab_boxes:
                    if name == e['id'] + '_lbl':
                        continue
                    for k in range(1, n):
                        px, py = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                        if lx - 3 < px < lx + lw + 3 and ly - 3 < py < ly + lh + 3:
                            errs.append(f'đường {e["id"]} đè nhãn {name}')
                            break
                # dọc biên lane
                for ln in self.lanes:
                    if ln.kind == 'lane':
                        for bx in (ln.x, ln.x + ln.w):
                            if abs(a[0] - b[0]) < 0.5 and abs(a[0] - bx) < 8 and abs(a[1] - b[1]) > 4:
                                errs.append(f'đường {e["id"]} chạy dọc biên lane {ln.id}')
                    if ln.kind == 'hlane':
                        for by in (ln.y, ln.y + ln.h):
                            if abs(a[1] - b[1]) < 0.5 and abs(a[1] - by) < 8 and abs(a[0] - b[0]) > 4:
                                errs.append(f'đường {e["id"]} chạy dọc biên lane {ln.id}')
        # đường với đường
        def inter(p, q, r, s_):
            d = (q[0] - p[0]) * (s_[1] - r[1]) - (q[1] - p[1]) * (s_[0] - r[0])
            if abs(d) < 1e-9:
                # song song: chồng nếu cùng đường thẳng và có đoạn chung
                L = math.dist(p, q) or 1
                gap = abs((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / L
                if gap >= 6:          # song song cách nhau dưới 6px cũng coi như trùng
                    return None
                ax = 0 if abs(q[0] - p[0]) > abs(q[1] - p[1]) else 1
                lo1, hi1 = sorted((p[ax], q[ax]))
                lo2, hi2 = sorted((r[ax], s_[ax]))
                if min(hi1, hi2) - max(lo1, lo2) > 2:
                    return 'chồng'
                return None
            t = ((r[0] - p[0]) * (s_[1] - r[1]) - (r[1] - p[1]) * (s_[0] - r[0])) / d
            u = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
            if 0 <= t <= 1 and 0 <= u <= 1:
                return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
            return None
        for i, e in enumerate(self.es):
            for f in self.es[i + 1:]:
                shared = {e['src'], e['tgt']} & {f['src'], f['tgt']}
                for a, b in self._segs(e):
                    for c, d_ in self._segs(f):
                        r = inter(a, b, c, d_)
                        if r is None:
                            continue
                        if r == 'chồng':
                            # hai đường vào cùng một đích, gộp ở đoạn cuối: vẫn là chồng -> báo
                            errs.append(f'hai đường chồng nhau: {e["id"]} / {f["id"]}')
                            continue
                        near_shared = any(self.vs[x].inside(r[0], r[1], m=4) for x in shared)
                        if not near_shared:
                            errs.append(f'hai đường cắt nhau: {e["id"]} x {f["id"]} tại ({r[0]:.0f},{r[1]:.0f})')
        # nhãn với hình, nhãn với nhãn
        for i, (n, (x, y, w, h)) in enumerate(lab_boxes):
            for v in self.vs.values():
                if v.obstacle and not (x + w <= v.x or v.x + v.w <= x or y + h <= v.y or v.y + v.h <= y):
                    if v.kind in ('uc', 'gw', 'start', 'end'):
                        pts = [(x + w * i / 10, y + h * j / 4) for i in range(11) for j in range(5)]
                        if not any(v.inside(px, py, m=2) for px, py in pts):
                            continue
                    errs.append(f'nhãn {n} đè hình {v.id}')
            for m, (x2, y2, w2, h2) in lab_boxes[i + 1:]:
                if not (x + w <= x2 or x2 + w2 <= x or y + h <= y2 or y2 + h2 <= y):
                    errs.append(f'nhãn {n} đè nhãn {m}')
        # chữ / hình đè biên lane
        for v in list(self.vs.values()) + [V(n, *b, '', '', 'text') for n, b, lab in self.labels if lab]:
            if v.id == 'title' or v.id.startswith('lg'):
                continue
            for ln in self.lanes:
                if ln.kind == 'lane' and ln.y <= v.y <= ln.y + ln.h:
                    for bx in (ln.x, ln.x + ln.w):
                        if v.x - 2 < bx < v.x + v.w + 2:
                            errs.append(f'{v.id} đè biên lane {ln.id}')
                if ln.kind == 'hlane' and ln.x <= v.x <= ln.x + ln.w:
                    for by in (ln.y, ln.y + ln.h):
                        if v.y - 2 < by < v.y + v.h + 2:
                            errs.append(f'{v.id} đè biên lane {ln.id}')
        # hình với hình
        vl = [v for v in self.vs.values() if v.obstacle]
        for i, v in enumerate(vl):
            for u in vl[i + 1:]:
                if not (v.x + v.w <= u.x or u.x + u.w <= v.x or v.y + v.h <= u.y or u.y + u.h <= v.y):
                    errs.append(f'hình đè hình: {v.id} / {u.id}')
        return errs

    # ---------- xuất ----------
    def xml(self):
        out = ['<mxfile host="drawio"><diagram name="' + esc(self.name) + '"><mxGraphModel dx="1200" dy="800" grid="0" '
               'gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" math="0" '
               'shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>']
        for v in self.lanes:
            out.append(f'<mxCell id="{v.id}" value="{esc(v.text)}" style="{v.style}" vertex="1" parent="1">'
                       f'<mxGeometry x="{v.x}" y="{v.y}" width="{v.w}" height="{v.h}" as="geometry"/></mxCell>')
        out += self.extra
        for e in self.es:
            pts = ''.join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in e['via'])
            arr = f'<Array as="points">{pts}</Array>' if pts else ''
            out.append(f'<mxCell id="{e["id"]}" value="" style="{e["style"]}" edge="1" parent="1" source="{e["src"]}" '
                       f'target="{e["tgt"]}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
        for v in self.vs.values():
            out.append(f'<mxCell id="{v.id}" value="{esc(v.text)}" style="{v.style}" vertex="1" parent="1">'
                       f'<mxGeometry x="{v.x}" y="{v.y}" width="{v.w}" height="{v.h}" as="geometry"/></mxCell>')
        out += self.top
        for n, (x, y, w, h), lab in self.labels:
            if lab is None:
                continue
            text, color = lab
            out.append(f'<mxCell id="{n}" value="{esc(text)}" style="text;html=1;align=center;verticalAlign=middle;fontSize=12;'
                       f'fontColor={color};labelBackgroundColor=none;" vertex="1" parent="1">'
                       f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        out.append('</root></mxGraphModel></diagram></mxfile>')
        return ''.join(out)

    def save(self, path, strict=True):
        errs = self.check()
        for x in errs:
            print('  !', x)
        open(path, 'w', encoding='utf-8').write(self.xml())
        print(f'saved {path} ({len(errs)} lỗi soát)')
        return errs


ASSOC = 'html=1;endArrow=none;strokeColor=#555555;strokeWidth=1.5;'
INCL = 'html=1;endArrow=open;endSize=10;dashed=1;strokeColor=#555555;strokeWidth=1.3;'
GEN = 'html=1;endArrow=block;endFill=0;endSize=14;strokeColor=#555555;strokeWidth=1.5;'


def legend(d, x, y, items, gap=24):
    """items: list of (kind, text). kind: start_end, task, sys, gw, loop, store, note."""
    cx = x
    for i, (k, t) in enumerate(items):
        if k == 'start_end':
            d.add(V(f'lg{i}a', cx, y, 24, 24, '', 'ellipse;html=1;fillColor=#d5e8d4;strokeColor=#82b366;strokeWidth=2;', 'start'))
            d.add(V(f'lg{i}b', cx + 30, y, 24, 24, '', 'ellipse;html=1;fillColor=#f8cecc;strokeColor=#b85450;strokeWidth=3;', 'end'))
            w0 = 60
        elif k in ('task', 'sys'):
            fill, stroke = ('#e1d5e7', '#9673a6') if k == 'sys' else ('#dae8fc', '#6c8ebf')
            d.add(V(f'lg{i}a', cx, y, 44, 24, '', f'rounded=1;html=1;fillColor={fill};strokeColor={stroke};', 'rect'))
            w0 = 50
        elif k == 'gw':
            d.add(V(f'lg{i}a', cx + 2, y - 2, 28, 28, 'X', 'rhombus;html=1;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=11;fontStyle=1;', 'gw'))
            w0 = 38
        elif k == 'loop':
            d.legend_line(f'lg{i}a', cx, y + 12, 44)
            w0 = 50
        elif k == 'store':
            d.add(V(f'lg{i}a', cx, y - 4, 36, 32, '', 'shape=cylinder3;html=1;boundedLbl=1;size=6;fillColor=#f5f5f5;strokeColor=#666666;', 'rect'))
            w0 = 42
        tw = len(t) * 13 * 0.55 + 10
        d.text(f'lg{i}t', cx + w0, y - 4, tw, 32, t, fs=13, color='#333333')
        cx += w0 + tw + gap
    return cx
