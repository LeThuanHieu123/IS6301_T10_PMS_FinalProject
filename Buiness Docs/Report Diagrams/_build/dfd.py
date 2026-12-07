"""DFD ký hiệu Gane-Sarson: DFD-0 ngữ cảnh, DFD mức 0 (8 process theo SP1 .. SP8), DFD-1.1 .. DFD-1.8.
Nguồn từng luồng: code prototype và BR, ghi ở README mục 5. Chạy: python dfd.py ../dfd [lọc]; phải in "0 lỗi soát".

Bố cục: mỗi process một hàng; tác nhân ngoài ở cột trái (hoặc phải), kho dữ liệu ở cột phải; mọi luồng là đoạn thẳng ngang
giữa hai cột kề nhau nên không có đường cắt nhau. Tác nhân / kho lặp lại trong cùng hình được đánh dấu bản lặp theo
Gane-Sarson (vạch chéo góc dưới phải của tác nhân, vạch đứng thêm bên trái của kho)."""
import sys
from dio import D, V, EDGE

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

ENT = {'CHR': 'Corporate HR', 'CAHR': 'Campus HR', 'L1': 'L1 Manager', 'EMP': 'Employee', 'HRMS': 'HRMS',
       'SRC': 'Hệ thống nguồn achievement (Auto Rating)'}
STO = {'D1': 'Tổ chức - tài khoản', 'D2': 'Thư viện - template', 'D3': 'Bản campus', 'D4': 'Policy - chu kỳ',
       'D5': 'Goal sheet - đánh giá', 'D6': 'Chuẩn hóa', 'D7': 'Thông báo - nhật ký'}

S = 46            # khoảng cách hai luồng
EW, PW, SW = 230, 270, 270
GAP = 330         # khoảng trống giữa hai cột (chỗ ghi nhãn luồng)
ITEM_GAP, ROW_GAP = 22, 48
FLOW = EDGE + 'rounded=0;'

ENT_STYLE = ('rounded=0;whiteSpace=wrap;html=1;fillColor=#f5f5f5;strokeColor=#333333;strokeWidth=2;fontSize=14;'
             'fontStyle=1;')
PROC_STYLE = ('rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;strokeWidth=1.5;'
              'fontSize=14;verticalAlign=top;spacingTop=2;')
STORE_STYLE = ('shape=partialRectangle;right=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#333333;'
               'strokeWidth=1.5;fontSize=13;align=left;spacingLeft=52;')


def line(d, id, x1, y1, x2, y2, color='#333333', width=1.5, arrow='none'):
    d.top.append(f'<mxCell id="{id}" value="" style="endArrow={arrow};endFill=1;html=1;strokeColor={color};strokeWidth={width};" '
                   f'edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/>'
                   f'<mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')


class Dfd:
    def __init__(self, name, title):
        self.d = D(name)
        self.d.title(20, 8, 1600, title)
        self.seen = set()
        self.n = 0

    def _id(self, p):
        self.n += 1
        return f'{p}{self.n}'

    def entity(self, key, x, y, h):
        id = self._id('e')
        self.d.add(V(id, x, y, EW, h, ENT[key], ENT_STYLE, 'rect', fs=14))
        if key in self.seen:   # bản lặp
            line(self.d, id + '_dup', x + EW - 20, y + h, x + EW, y + h - 20, width=2)
        self.seen.add(key)
        return id

    def store(self, key, x, y, h):
        id = self._id('s')
        self.d.add(V(id, x, y, SW, h, f'<b>{key}</b>&nbsp;&nbsp;{STO[key]}', STORE_STYLE, 'rect', fs=13, pad=30))
        line(self.d, id + '_sep', x + 44, y, x + 44, y + h)
        if key in self.seen:
            line(self.d, id + '_dup', x + 8, y, x + 8, y + h)
        self.seen.add(key)
        return id

    def process(self, num, name, x, y, h):
        id = self._id('p')
        self.d.add(V(id, x, y, PW, h, f'<b>{num}</b><br><br>{name}', PROC_STYLE, 'rect', fs=14))
        line(self.d, id + '_band', x, y + 30, x + PW, y + 30, color='#6c8ebf')
        return id

    def _side(self, items):
        hs = [max(64, S * len(fl)) for _, fl in items]
        return hs, sum(hs) + ITEM_GAP * max(0, len(items) - 1)

    def _flows(self, a_id, a_side, p_id, items_y, flows, x_left, x_right, outward_dirs):
        """Đường thẳng ngang giữa vật a (một cột) và process; outward_dirs = hướng đi từ process ra vật."""
        a, p = self.d.vs[a_id], self.d.vs[p_id]
        k = len(flows)
        for i, (dirn, label) in enumerate(flows):
            y = a.y + a.h * (i + 0.5) / k
            assert len(label) <= 44, label
            fy_a, fy_p = (y - a.y) / a.h, (y - p.y) / p.h
            ax, px = (1, 0) if a_side == 'left' else (0, 1)
            if dirn in outward_dirs:
                self.d.flow(self._id('f'), p_id, a_id, exit=(px, fy_p), entry=(ax, fy_a), style=FLOW)
            else:
                self.d.flow(self._id('f'), a_id, p_id, exit=(ax, fy_a), entry=(px, fy_p), style=FLOW)
            w = len(label) * 12 * 0.56 + 10
            self.d.labels.append((self._id('l'), ((x_left + x_right) / 2 - w / 2, y - 23, w, 18), (label, '#333333')))

    def row(self, x0, y0, num, name, left, right):
        """left: [(entity, [(in|out, nhãn)])]; right: [(D? hoặc entity, [(r|w|in|out, nhãn)])]."""
        lh, ltot = self._side(left)
        rh, rtot = self._side(right)
        h = max(ltot, rtot, 140)
        px = x0 + EW + GAP
        rx = px + PW + GAP
        pid = self.process(num, name, px, y0, h)
        y = y0 + (h - ltot) / 2
        for (key, fl), hh in zip(left, lh):
            eid = self.entity(key, x0, y, hh)
            self._flows(eid, 'left', pid, y, fl, x0 + EW, px, ('out',))
            y += hh + ITEM_GAP
        y = y0 + (h - rtot) / 2
        for (key, fl), hh in zip(right, rh):
            sid = self.store(key, rx, y, hh) if key in STO else self.entity(key, rx, y, hh)
            self._flows(sid, 'right', pid, y, fl, px + PW, rx, ('w', 'out'))
            y += hh + ITEM_GAP
        return h

    def rows(self, specs, x0=40, y0=70, per_col=None):
        """specs: [(num, name, left, right)]; per_col: số hàng mỗi cột (chia hai cột khi hình dài)."""
        per_col = per_col or len(specs)
        y, col, bottom = y0, 0, y0
        for i, sp in enumerate(specs):
            if i and i % per_col == 0:
                col += 1
                y = y0
            x = x0 + col * (EW + PW + SW + 2 * GAP + 120)
            y += self.row(x, y, *sp) + ROW_GAP
            bottom = max(bottom, y)
        self.legend(x0, bottom + 10)
        return self

    def legend(self, x, y):
        d = self.d
        d.add(V('lg_e', x, y, 120, 36, 'Tác nhân ngoài', ENT_STYLE.replace('fontSize=14', 'fontSize=12'), 'rect', fs=12))
        d.add(V('lg_p', x + 150, y, 120, 36, 'Tiến trình', PROC_STYLE.replace('verticalAlign=top;', 'verticalAlign=middle;')
                .replace('fontSize=14', 'fontSize=12'), 'rect', fs=12))
        d.add(V('lg_s', x + 300, y, 170, 36, '<b>D</b>&nbsp;&nbsp;Kho dữ liệu', STORE_STYLE.replace('fontSize=13', 'fontSize=12')
                .replace('spacingLeft=52', 'spacingLeft=10'), 'rect', fs=12, pad=4))
        line(d, 'lg_s_sep', x + 326, y, x + 326, y + 36)
        line(d, 'lg_f', x + 490, y + 18, x + 570, y + 18, color='#444444', arrow='block')
        d.text('lg_ft', x + 578, y + 8, 110, 20, 'Luồng dữ liệu', fs=12)
        d.add(V('lg_d', x + 690, y, 120, 36, 'Bản lặp', ENT_STYLE.replace('fontSize=14', 'fontSize=12'), 'rect', fs=12))
        line(d, 'lg_d_dup', x + 790, y + 36, x + 810, y + 16, width=2)

    def save(self, path):
        return self.d.save(path)


# ---------------------------------------------------------------- DFD-0 ngữ cảnh
def dfd0():
    g = Dfd('DFD-0', 'DFD-0. Sơ đồ ngữ cảnh hệ thống PMS')
    left = [('CHR', [('in', 'KRA - KPI, template, policy, tài khoản'), ('in', 'duyệt yêu cầu, mức chuẩn hóa, Publish'),
                     ('out', 'yêu cầu sửa template, Calibration Board'), ('out', 'thông báo')]),
            ('CAHR', [('in', 'chu kỳ, Apply, yêu cầu sửa template'), ('in', 'giao lại, gia hạn, trao đổi Year-End'),
                      ('out', 'kết quả duyệt, thông báo, nhắc hạn')]),
            ('L1', [('in', 'đánh giá Mid-Year, Year-End, comment'), ('out', 'goal sheet direct report, thông báo')])]
    right = [('EMP', [('in', 'Submit mục tiêu, tự đánh giá, comment'), ('out', 'mục tiêu, kết quả đánh giá, thông báo')]),
             ('HRMS', [('in', 'hồ sơ nhân viên, Reports To, status')]),
             ('SRC', [('in', 'achievement của KPI Auto Rating')])]
    return g.rows([('0', 'Hệ thống PMS', left, right)])


# ---------------------------------------------------------------- DFD mức 0
def dfd_l0():
    g = Dfd('DFD-L0', 'DFD mức 0. Tám tiến trình theo SP1 .. SP8')
    specs = [
        ('1', 'Thiết lập master data và template (SP1)',
         [('CHR', [('in', 'KRA - KPI, template, rubric'), ('in', 'policy, tài khoản, cấu hình thông báo')]),
          ('CAHR', [('out', 'thông báo yêu cầu bị rút')])],
         [('D2', [('w', 'KRA - KPI, template, rubric')]), ('D3', [('w', 'bản campus New / Revoked')]),
          ('D4', [('w', 'Appraisal Policy')]), ('D1', [('w', 'tài khoản')]), ('D7', [('w', 'cấu hình, thông báo')])]),
        ('2', 'Mở chu kỳ, cấu hình template cấp campus (SP2)',
         [('CAHR', [('in', 'chu kỳ, Theo / Giữ, đề xuất sửa'), ('out', 'thông báo Yêu cầu bị từ chối')]),
          ('CHR', [('in', 'duyệt / từ chối, lý do'), ('out', 'thông báo Có yêu cầu sửa đổi mới')])],
         [('D4', [('r', 'policy Active'), ('w', 'chu kỳ')]), ('D2', [('r', 'template Published')]),
          ('D3', [('r', 'bản đang dùng'), ('w', 'bản campus, yêu cầu sửa')]), ('D7', [('w', 'thông báo')])]),
        ('3', 'Giao mục tiêu (SP3)',
         [('HRMS', [('in', 'hồ sơ nhân viên, Reports To')]), ('CAHR', [('in', 'template giao lại')]),
          ('EMP', [('out', 'thông báo Đã giao mục tiêu')]), ('CHR', [('out', 'thông báo chưa có template')])],
         [('D1', [('w', 'hồ sơ nhân viên'), ('r', 'nhân viên, tài khoản')]), ('D3', [('r', 'bản đang dùng')]),
          ('D5', [('w', 'goal sheet')]), ('D7', [('w', 'thông báo')])]),
        ('4', 'Xem và nộp mục tiêu (SP4)',
         [('EMP', [('in', 'lần mở rubric, Submit'), ('out', 'mục tiêu, rubric, nhắc hạn')]),
          ('CAHR', [('out', 'nhắc Submit lại quá hạn')])],
         [('D3', [('r', 'bản mới khi áp lại')]), ('D5', [('r', 'goal sheet'), ('w', 'goal sheet Goal Submitted')]),
          ('D7', [('w', 'thông báo')])]),
        ('5', 'Mid-Year: nhân viên tự đánh giá (SP5)',
         [('EMP', [('in', 'tự đánh giá Mid-Year, comment')]), ('SRC', [('in', 'achievement Mid-Year')]),
          ('L1', [('out', 'thông báo đã tự đánh giá, comment mới')])],
         [('D5', [('r', 'goal sheet'), ('w', 'tự đánh giá Mid-Year, comment')]), ('D7', [('w', 'thông báo')])]),
        ('6', 'Mid-Year: L1 đánh giá và đóng Mid-Year (SP6)',
         [('L1', [('in', 'đánh giá Mid-Year, comment')]), ('EMP', [('out', 'thông báo L1 đã đánh giá, comment mới')])],
         [('D4', [('r', 'ngày đóng Mid-Year')]), ('D5', [('r', 'goal sheet'), ('w', 'đánh giá L1, Mid-Year Completed')]),
          ('D7', [('w', 'thông báo')])]),
        ('7', 'Year-End: đánh giá và tính điểm (SP7)',
         [('EMP', [('in', 'tự đánh giá Year-End')]), ('L1', [('in', 'đánh giá Year-End, trao đổi'), ('out', 'nhắc đánh giá')]),
          ('CAHR', [('in', 'gia hạn, trao đổi'), ('out', 'nhắc L1 trễ hạn')]),
          ('CHR', [('in', 'gia hạn, trao đổi (goal sheet Campus HR)')]), ('SRC', [('in', 'achievement Year-End')])],
         [('D4', [('r', 'tỷ lệ self, hạn, ngày gia hạn tối đa')]),
          ('D5', [('r', 'goal sheet'), ('w', 'đánh giá, điểm Year-End')]), ('D7', [('w', 'thông báo')])]),
        ('8', 'Chuẩn hóa và công bố kết quả (SP8)',
         [('CHR', [('in', 'cài đặt, mức chuẩn hóa, Publish'), ('out', 'Calibration Board')]),
          ('EMP', [('out', 'thông báo đã công bố kết quả')])],
         [('D5', [('r', 'điểm Year-End'), ('w', 'điểm cuối cùng, Published')]),
          ('D6', [('r', 'guideline'), ('w', 'mức chuẩn hóa, cài đặt')]), ('D4', [('w', 'chu kỳ Published, Closed')]),
          ('D7', [('w', 'thông báo')])]),
    ]
    return g.rows(specs, per_col=4)


# ---------------------------------------------------------------- DFD mức 1
def l1_1():
    return Dfd('DFD-1.1', 'DFD-1.1. Thiết lập master data và template (SP1)').rows([
        ('1.1', 'Quản lý KRA - KPI', [('CHR', [('in', 'KRA - KPI')])], [('D2', [('w', 'KRA - KPI')])]),
        ('1.2', 'Soạn template và rubric', [('CHR', [('in', 'template, trọng số, rubric')])],
         [('D2', [('r', 'KPI Active'), ('w', 'template Draft, rubric')])]),
        ('1.3', 'Publish / Revoke template', [('CHR', [('in', 'lệnh Publish / Revoke, lý do')]),
                                              ('CAHR', [('out', 'thông báo yêu cầu bị rút')])],
         [('D2', [('w', 'version template')]), ('D4', [('r', 'chu kỳ đang chạy')]),
          ('D3', [('w', 'bản campus New / Revoked')]), ('D7', [('w', 'thông báo')])]),
        ('1.4', 'Quản lý Appraisal Policy', [('CHR', [('in', 'policy, lý do thay đổi')])],
         [('D4', [('w', 'policy, version policy')])]),
        ('1.5', 'Quản lý tài khoản', [('CHR', [('in', 'tài khoản, role, campus phụ trách')])],
         [('D1', [('r', 'nhân viên Active'), ('w', 'tài khoản')])]),
        ('1.6', 'Cấu hình thông báo', [('CHR', [('in', 'bật / tắt, mẫu, lịch nhắc')])],
         [('D7', [('w', 'cấu hình thông báo')])]),
    ])


def l1_2():
    return Dfd('DFD-1.2', 'DFD-1.2. Mở chu kỳ, cấu hình template cấp campus (SP2)').rows([
        ('2.1', 'Tạo, kích hoạt chu kỳ', [('CAHR', [('in', 'chu kỳ, lệnh kích hoạt')]),
                                          ('CHR', [('out', 'thông báo chưa có policy')])],
         [('D4', [('r', 'policy Active'), ('w', 'chu kỳ Active')]), ('D3', [('w', 'bản campus New')]),
          ('D7', [('w', 'thông báo')])]),
        ('2.2', 'Apply template', [('CAHR', [('in', 'Theo / Giữ, Apply')])],
         [('D2', [('r', 'version template')]), ('D3', [('w', 'bản đang dùng Applied')])]),
        ('2.3', 'Gửi yêu cầu sửa template', [('CAHR', [('in', 'đề xuất sửa, item Giữ')]),
                                             ('CHR', [('out', 'thông báo Có yêu cầu sửa đổi mới')])],
         [('D3', [('w', 'yêu cầu Waiting Approval')]), ('D7', [('w', 'thông báo')])]),
        ('2.4', 'Duyệt / từ chối yêu cầu', [('CHR', [('in', 'duyệt / từ chối, lý do')]),
                                            ('CAHR', [('out', 'thông báo được duyệt / bị từ chối')])],
         [('D3', [('r', 'yêu cầu, dòng New / Old'), ('w', 'yêu cầu Approved / Rejected')]), ('D7', [('w', 'thông báo')])]),
        ('2.5', 'Withdraw, tự Rejected ở ngày khóa', [('CAHR', [('in', 'Withdraw'), ('out', 'thông báo hệ thống từ chối')])],
         [('D4', [('r', 'ngày khóa')]), ('D3', [('w', 'yêu cầu Withdrawn / Rejected')]), ('D7', [('w', 'thông báo')])]),
    ])


def l1_3():
    return Dfd('DFD-1.3', 'DFD-1.3. Giao mục tiêu (SP3)').rows([
        ('3.1', 'Nhận thay đổi HRMS', [('HRMS', [('in', 'hồ sơ nhân viên, Reports To, status')])],
         [('D1', [('w', 'hồ sơ nhân viên, tài khoản Locked')]), ('D5', [('w', 'L1 của goal sheet')])]),
        ('3.2', 'Giao mục tiêu tự động', [('EMP', [('out', 'thông báo Đã giao mục tiêu')]),
                                          ('CHR', [('out', 'thông báo chưa có template')])],
         [('D1', [('r', 'nhân viên eligible, tài khoản')]), ('D3', [('r', 'bản đang dùng')]),
          ('D5', [('w', 'goal sheet Assigned / Exception')]), ('D7', [('w', 'thông báo')])]),
        ('3.3', 'Giao lại goal sheet trùng template', [('CAHR', [('in', 'template chọn')]),
                                                      ('EMP', [('out', 'thông báo Đã giao mục tiêu')])],
         [('D3', [('r', 'template khớp, bản đang dùng')]), ('D5', [('w', 'goal sheet Assigned')])]),
        ('3.4', 'Nhắc Apply template', [('CAHR', [('out', 'nhắc Apply template')])],
         [('D5', [('r', 'nhân viên chưa được giao')]), ('D7', [('r', 'lịch nhắc')])]),
    ])


def l1_4():
    return Dfd('DFD-1.4', 'DFD-1.4. Xem và nộp mục tiêu (SP4)').rows([
        ('4.1', 'Xem mục tiêu và rubric', [('EMP', [('in', 'lần mở rubric'), ('out', 'mục tiêu, rubric')])],
         [('D5', [('r', 'goal sheet'), ('w', 'thời điểm xem rubric')])]),
        ('4.2', 'Submit mục tiêu', [('EMP', [('in', 'Submit')])], [('D5', [('w', 'goal sheet Goal Submitted')])]),
        ('4.3', 'Áp lại goal sheet', [('EMP', [('out', 'thông báo goal sheet được áp lại')]),
                                      ('L1', [('out', 'thông báo goal sheet được áp lại')])],
         [('D3', [('r', 'bản đang dùng mới')]), ('D5', [('w', 'goal sheet Assigned, hạn Submit lại')]),
          ('D7', [('w', 'thông báo')])]),
        ('4.4', 'Nhắc nộp và Submit lại', [('EMP', [('out', 'nhắc nộp mục tiêu')]),
                                           ('CAHR', [('out', 'nhắc Submit lại quá hạn')])],
         [('D5', [('r', 'goal sheet chưa nộp')]), ('D7', [('r', 'lịch nhắc')])]),
    ])


def l1_5():
    return Dfd('DFD-1.5', 'DFD-1.5. Mid-Year: nhân viên tự đánh giá (SP5)').rows([
        ('5.1', 'Đồng bộ achievement', [('SRC', [('in', 'achievement Mid-Year')])],
         [('D5', [('w', 'achievement của KPI Auto Rating')])]),
        ('5.2', 'Tự đánh giá Mid-Year', [('EMP', [('in', 'achievement, mức, nhận xét, Tổng kết')]),
                                         ('L1', [('out', 'thông báo đã tự đánh giá')])],
         [('D5', [('r', 'goal sheet, rubric'), ('w', 'tự đánh giá, Self-Rated')]), ('D7', [('w', 'thông báo')])]),
        ('5.3', 'Comment Mid-Year', [('EMP', [('in', 'comment, trả lời, file, cảm xúc')]),
                                     ('L1', [('out', 'thông báo comment mới')])],
         [('D5', [('w', 'comment, file, cảm xúc')]), ('D7', [('w', 'thông báo')])]),
        ('5.4', 'Nhắc tự đánh giá Mid-Year', [('EMP', [('out', 'nhắc tự đánh giá Mid-Year')])],
         [('D5', [('r', 'goal sheet chưa tự đánh giá')]), ('D7', [('r', 'lịch nhắc')])]),
    ])


def l1_6():
    return Dfd('DFD-1.6', 'DFD-1.6. Mid-Year: L1 đánh giá và đóng Mid-Year (SP6)').rows([
        ('6.1', 'L1 đánh giá Mid-Year', [('L1', [('in', 'achievement, mức, nhận xét, Tổng kết')]),
                                         ('EMP', [('out', 'thông báo L1 đã đánh giá')])],
         [('D1', [('r', 'Reports To, backup')]), ('D5', [('r', 'goal sheet'), ('w', 'đánh giá L1, Manager-Rated')]),
          ('D7', [('w', 'thông báo')])]),
        ('6.2', 'Comment Mid-Year', [('L1', [('in', 'comment, trả lời, file, cảm xúc')]),
                                     ('EMP', [('out', 'thông báo comment mới')])],
         [('D5', [('w', 'comment, file, cảm xúc')]), ('D7', [('w', 'thông báo')])]),
        ('6.3', 'Nhắc L1 đánh giá Mid-Year', [('L1', [('out', 'nhắc L1 đánh giá Mid-Year')])],
         [('D5', [('r', 'goal sheet chờ L1')]), ('D7', [('r', 'lịch nhắc')])]),
        ('6.4', 'Đóng Mid-Year', [],
         [('D4', [('r', 'ngày đóng Mid-Year')]), ('D5', [('w', 'nộp thay, Mid-Year Completed, cờ')])]),
    ])


def l1_7():
    return Dfd('DFD-1.7', 'DFD-1.7. Year-End: đánh giá và tính điểm (SP7)').rows([
        ('7.1', 'Tự đánh giá Year-End', [('EMP', [('in', 'achievement, mức, nhận xét, Tổng kết')]),
                                         ('L1', [('out', 'thông báo đã tự đánh giá Year-End')])],
         [('D5', [('r', 'goal sheet'), ('w', 'tự đánh giá Year-End')]), ('D7', [('w', 'thông báo')])]),
        ('7.2', 'Gia hạn và khóa hết hạn tự đánh giá', [('CAHR', [('in', 'hạn mới, lý do')]),
                                                       ('CHR', [('in', 'hạn mới, lý do (goal sheet Campus HR)')])],
         [('D4', [('r', 'ngày gia hạn tối đa')]), ('D5', [('w', 'hạn mới, 5B, Self-Missing')])]),
        ('7.3', 'L1 đánh giá Year-End', [('L1', [('in', 'achievement, mức, nhận xét, Tổng kết')]),
                                         ('SRC', [('in', 'achievement Year-End')])],
         [('D5', [('r', 'goal sheet'), ('w', 'đánh giá L1')])]),
        ('7.4', 'Trao đổi L1 ↔ HR', [('L1', [('in', 'trao đổi')]), ('CAHR', [('in', 'trao đổi')]),
                                     ('CHR', [('in', 'trao đổi (goal sheet Campus HR)')])],
         [('D5', [('w', 'trao đổi Year-End')])]),
        ('7.5', 'Nhắc và khóa L1 quá hạn', [('L1', [('out', 'nhắc đánh giá, trễ hạn')]),
                                           ('CAHR', [('out', 'nhắc L1 trễ hạn')])],
         [('D4', [('r', 'hạn tối đa của policy')]), ('D5', [('w', 'Manager-Missing, cờ')]), ('D7', [('r', 'lịch nhắc')])]),
        ('7.6', 'Tính điểm Year-End', [],
         [('D4', [('r', 'tỷ lệ self : L1')]), ('D5', [('r', 'mức hai bên'), ('w', 'điểm Year-End, Pre-Normalized')])]),
    ], per_col=3)


def l1_8():
    return Dfd('DFD-1.8', 'DFD-1.8. Chuẩn hóa và công bố kết quả (SP8)').rows([
        ('8.1', 'Cài đặt chuẩn hóa', [('CHR', [('in', 'guideline, số nhân viên tối thiểu')])],
         [('D6', [('w', 'cài đặt chuẩn hóa')])]),
        ('8.2', 'Chuẩn hóa trên Calibration Board', [('CHR', [('in', 'mức chuẩn hóa, lý do'), ('out', 'Calibration Board')])],
         [('D5', [('r', 'điểm Year-End'), ('w', 'điểm cuối cùng, Normalized')]),
          ('D6', [('r', 'guideline'), ('w', 'mức chuẩn hóa, lịch sử')])]),
        ('8.3', 'Publish kết quả campus', [('CHR', [('in', 'Publish, lý do No Change')]),
                                           ('EMP', [('out', 'thông báo đã công bố kết quả')])],
         [('D5', [('w', 'goal sheet Published')]), ('D6', [('w', 'bản lưu cài đặt')]), ('D4', [('w', 'chu kỳ Published')]),
          ('D7', [('w', 'thông báo')])]),
        ('8.4', 'Đóng chu kỳ', [('CHR', [('in', 'lệnh đóng chu kỳ')])], [('D4', [('r', 'chu kỳ Published'), ('w', 'chu kỳ Closed')])]),
    ])


ALL = [('DFD-0_Ngu_canh', dfd0), ('DFD-L0_Muc_0', dfd_l0), ('DFD-1.1_SP1', l1_1), ('DFD-1.2_SP2', l1_2), ('DFD-1.3_SP3', l1_3),
       ('DFD-1.4_SP4', l1_4), ('DFD-1.5_SP5', l1_5), ('DFD-1.6_SP6', l1_6), ('DFD-1.7_SP7', l1_7), ('DFD-1.8_SP8', l1_8)]

if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    bad = 0
    for name, f in ALL:
        if len(sys.argv) > 2 and sys.argv[2] not in name:
            continue
        bad += len(f().save(f'{OUT}/{name}.drawio'))
    print('tổng lỗi soát:', bad)
