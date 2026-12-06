"""Activity AD-01 .. AD-04: swimlane DỌC (cột đứng, tên lane ở đầu cột), luồng chạy từ trên xuống như Buiness Docs/drawio/SP*.
Không ghi chú trên hình; giải thích và gốc BR / SP ở README.md."""
import sys
from dio import D, LOOP, legend

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
TW, TH, RP = 200, 62, 96          # cỡ task, khoảng cách hàng
R, Lf, T, B = (1, 0.5), (0, 0.5), (0.5, 0), (0.5, 1)
GREEN, RED, ORANGE = '#2D7600', '#B20000', '#9a6a00'
LEG = [('start_end', 'Bắt đầu / kết thúc'), ('task', 'User task'), ('sys', 'System task'),
       ('gw', 'Rẽ / gộp nhánh'), ('loop', 'Lặp lại')]


class G:
    """Lane là cột đứng; hàng r có tâm y(r)."""
    def __init__(self, d, lanes, widths, rows, x0=20, y0=64):
        self.d, self.y0 = d, y0
        self.h = 36 + 40 + rows * RP
        self.cols, x = {}, x0
        for i, (n, w) in enumerate(zip(lanes, widths)):
            d.lane(f'lane{i}', x, y0, w, self.h, n, i)
            self.cols[n] = (x, w)
            x += w
        self.right = x
        self.bottom = y0 + self.h

    def x(self, lane, dx=0):
        a, w = self.cols[lane]
        return a + w / 2 + dx

    def left(self, lane):
        return self.cols[lane][0]

    def y(self, r):
        return self.y0 + 36 + 40 + r * RP

    def task(self, id, lane, r, text, sys=False, w=TW, h=TH, dx=0):
        return self.d.task(id, self.x(lane, dx) - w / 2, self.y(r) - h / 2, w, h, text, sys=sys)

    def gw(self, id, lane, r, mark='X', dx=0):
        return self.d.gw(id, self.x(lane, dx), self.y(r), s=44, mark=mark)

    def start(self, id, lane, r, dx=0):
        return self.d.start(id, self.x(lane, dx), self.y(r), label='')

    def end(self, id, lane, r, dx=0):
        return self.d.end(id, self.x(lane, dx), self.y(r), label='')

    def q(self, id, lane, r, text, dx=30, w=130):
        """Câu hỏi của gateway: chữ nghiêng ngắn, đặt chéo phía trên gateway."""
        self.d.text(id, self.x(lane) + dx, self.y(r) - 44, w, 22, text, fs=12, italic=True)


def ad01():
    d = D('AD-01 Vòng đời một chu kỳ đánh giá')
    d.title(20, 10, 1300, 'AD-01. Vòng đời một chu kỳ đánh giá (SP1 - SP8)')
    L = ['CORPORATE HR', 'CAMPUS HR', 'EMPLOYEE', 'L1 MANAGER', 'SYSTEM']
    g = G(d, L, [270, 250, 250, 250, 250], 14)
    CH, CA, EM, LM, SY = L
    g.start('s', CH, 0)
    g.task('p', CH, 1, 'Tạo và kích hoạt Appraisal Policy')
    g.task('lib', CH, 2, 'Tạo KRA - KPI Library, Publish template')
    g.task('cyc', CA, 2, 'Kích hoạt Appraisal Cycle', w=190)
    g.task('app', CA, 3, 'Apply template', w=190)
    g.task('asg', SY, 3, 'Tự giao mục tiêu', sys=True, w=190)
    g.task('sub', EM, 4, 'Submit mục tiêu', w=190)
    g.task('mys', EM, 5, 'Tự đánh giá Mid-Year', w=190)
    g.task('myl', LM, 5, 'Đánh giá Mid-Year', w=190)
    g.task('myc', SY, 5, 'Đóng Mid-Year (31/07)', sys=True, w=190)
    g.task('yes', EM, 6, 'Tự đánh giá Year-End', w=190)
    g.task('yel', LM, 7, 'Đánh giá Year-End', w=190)
    g.task('cal', SY, 7, 'Tính điểm Year-End', sys=True, w=190)
    g.task('ntf', SY, 8, 'Báo bắt đầu chuẩn hóa (01/12)', sys=True, w=190)
    g.task('nor', CH, 8, 'Chuẩn hóa điểm của campus')
    g.task('pub', CH, 9, 'Publish kết quả của campus')
    d.fork('fk', g.x(CH), g.y(10), h=8, w=180)
    g.gw('gw', CH, 11)
    g.task('cls', CH, 12, 'Đóng chu kỳ', w=170)
    g.end('e1', CH, 13)
    g.task('rn', SY, 11, 'Gửi thông báo kết quả', sys=True, w=190)
    g.task('view', EM, 12, 'Xem kết quả cuối', w=190)
    g.end('e2', EM, 13)
    f = d.flow
    f('f1', 's', 'p'); f('f2', 'p', 'lib'); f('f3', 'lib', 'cyc', R, Lf); f('f4', 'cyc', 'app')
    f('f5', 'app', 'asg', R, Lf)
    f('f6', 'asg', 'sub', B, R, via=[(g.x(SY), g.y(4))])
    f('f7', 'sub', 'mys'); f('f8', 'mys', 'myl', R, Lf); f('f9', 'myl', 'myc', R, Lf)
    f('f10', 'myc', 'yes', B, R, via=[(g.x(SY), g.y(6))])
    f('f11', 'yes', 'yel', B, Lf, via=[(g.x(EM), g.y(7))])
    f('f12', 'yel', 'cal', R, Lf); f('f13', 'cal', 'ntf')
    f('f14', 'ntf', 'nor', Lf, R)
    f('f15', 'nor', 'pub'); f('f16', 'pub', 'fk')
    f('f17', 'fk', 'gw', (0.5, 1), T)
    f('f18', 'fk', 'rn', R, T, via=[(g.x(SY), g.y(10))])
    f('f19', 'gw', 'cls', label='Yes', lpos=(g.x(CH) + 8, g.y(11) + 24), lcolor=GREEN, lw=32)
    f('f20', 'cls', 'e1')
    xl = g.left(CH) + 22
    f('lp', 'gw', 'nor', Lf, T, via=[(xl, g.y(11)), (xl, g.y(8) - 64), (g.x(CH), g.y(8) - 64)], style=LOOP,
      label='No', lpos=(xl + 8, g.y(11) - 24), lcolor=ORANGE, lw=26)
    f('f21', 'rn', 'view', B, R, via=[(g.x(SY), g.y(12))])
    f('f22', 'view', 'e2')
    g.q('q', CH, 11, 'Đã Publish hết?', dx=22, w=106)
    legend(d, 30, g.bottom + 20, LEG)
    return d


def ad02a():
    d = D('AD-02a Thiết lập template và Publish')
    d.title(20, 10, 900, 'AD-02a. Thiết lập policy, KRA - KPI, template và Publish (SP1)')
    L = ['CORPORATE HR', 'SYSTEM']
    g = G(d, L, [420, 360], 12)
    CH, SY = L
    g.start('s', CH, 0)
    g.task('p', CH, 1, 'Tạo và kích hoạt Appraisal Policy')
    g.task('kpi', CH, 2, 'Tạo KRA - KPI (Draft → Active)')
    g.gw('mt', CH, 3, mark='')
    g.task('tpl', CH, 4, 'Tạo / sửa template, trọng số KRA - KPI')
    g.gw('g1', CH, 5)
    g.task('rub', CH, 6, 'Customize rubric')
    g.gw('g2', CH, 7, mark='')
    g.task('pb', CH, 8, 'Bấm Publish template')
    g.task('chk', SY, 8, 'Kiểm tra điều kiện publish', sys=True)
    g.gw('g3', SY, 9)
    g.task('ok', SY, 10, 'Template → Published, campus → New', sys=True, w=230)
    g.end('e', SY, 11)
    f = d.flow
    f('f1', 's', 'p'); f('f2', 'p', 'kpi'); f('f3', 'kpi', 'mt'); f('f4', 'mt', 'tpl'); f('f5', 'tpl', 'g1')
    f('f6', 'g1', 'rub', label='Yes', lpos=(g.x(CH) + 8, g.y(5) + 24), lcolor=GREEN, lw=32)
    xr = g.x(CH) + 150
    f('f7', 'g1', 'g2', R, R, via=[(xr, g.y(5)), (xr, g.y(7))], label='No', lpos=(g.x(CH) + 34, g.y(5) - 22),
      lcolor=RED, lw=26)
    f('f8', 'rub', 'g2'); f('f9', 'g2', 'pb'); f('f10', 'pb', 'chk', R, Lf); f('f11', 'chk', 'g3')
    f('f12', 'g3', 'ok', label='Yes', lpos=(g.x(SY) + 8, g.y(9) + 24), lcolor=GREEN, lw=32)
    f('f13', 'ok', 'e')
    xl = g.left(CH) + 26
    f('lp', 'g3', 'mt', Lf, Lf, via=[(xl, g.y(9)), (xl, g.y(3))], style=LOOP, label='No',
      lpos=(g.x(SY) - 60, g.y(9) - 24), lcolor=ORANGE, lw=26)
    g.q('q1', CH, 5, 'Customize rubric?', dx=-170, w=130)
    g.q('q3', SY, 9, 'Đủ điều kiện?', w=110)
    legend(d, 30, g.bottom + 20, LEG, gap=14)
    return d


def ad02b():
    d = D('AD-02b Campus Apply và giao mục tiêu')
    d.title(20, 10, 1200, 'AD-02b. Campus Apply template và giao mục tiêu (SP2 - SP4)')
    L = ['CORPORATE HR', 'SYSTEM', 'CAMPUS HR', 'EMPLOYEE']
    g = G(d, L, [250, 330, 340, 250], 14)
    CH, SY, CA, EM = L
    g.start('s', CA, 0)
    g.task('cyc', CA, 1, 'Kích hoạt Appraisal Cycle')
    g.gw('mr', CA, 2, mark='')
    g.task('rv', CA, 3, 'Xem template (status New)')
    g.gw('g4', CA, 4)
    g.task('prop', CA, 5, 'Đề xuất sửa, Send for Approval')
    g.task('nn', SY, 5, 'Báo Corporate HR: Có yêu cầu sửa đổi mới', sys=True, w=210)
    g.gw('g6', CH, 5)
    g.task('nrj', SY, 3, 'Báo Campus HR: Yêu cầu bị từ chối', sys=True, w=210)
    g.task('nap', SY, 6, 'Báo Campus HR: Yêu cầu được duyệt', sys=True, w=210)
    g.gw('g5', CA, 7, mark='')
    g.task('app', CA, 8, 'Apply template cho campus')
    g.task('asg', SY, 8, 'Automatically Assign Goal', sys=True)
    g.gw('g7', SY, 9)
    g.task('rea', CA, 9, 'Manually Re-Assign Goal')
    g.gw('mg', SY, 10, mark='')
    g.task('ne', SY, 11, 'Notify Employee', sys=True, w=180)
    g.task('view', EM, 11, 'Xem mục tiêu, rubric', w=190)
    g.task('sub', EM, 12, 'Submit mục tiêu', w=190)
    g.end('e2', EM, 13)
    g.task('ntf', SY, 12, 'Notify Corporate HR, Campus HR', sys=True, w=180)
    g.end('e1', SY, 13)
    f = d.flow
    f('f1', 's', 'cyc'); f('f2', 'cyc', 'mr'); f('f3', 'mr', 'rv'); f('f4', 'rv', 'g4')
    f('f5', 'g4', 'prop', label='Yes', lpos=(g.x(CA) + 8, g.y(4) + 24), lcolor=GREEN, lw=32)
    xr = g.x(CA) + 145
    f('f6', 'g4', 'g5', R, R, via=[(xr, g.y(4)), (xr, g.y(7))], label='No', lpos=(g.x(CA) + 34, g.y(4) - 22),
      lcolor=RED, lw=26)
    f('f7', 'prop', 'nn', Lf, R); f('f7b', 'nn', 'g6', Lf, R)
    f('f8', 'g6', 'nap', B, Lf, via=[(g.x(CH), g.y(6))], label='Approve', lpos=(g.x(CH) + 8, g.y(5) + 26),
      lcolor=GREEN, lw=60)
    f('f8b', 'nap', 'g5', B, Lf, via=[(g.x(SY), g.y(7))])
    f('f9', 'g6', 'nrj', T, Lf, via=[(g.x(CH), g.y(3))], style=LOOP, label='Reject', lpos=(g.x(CH) + 8, g.y(5) - 46),
      lcolor=ORANGE, lw=50)
    f('f9b', 'nrj', 'mr', T, Lf, via=[(g.x(SY), g.y(2))], style=LOOP)
    f('f10', 'g5', 'app'); f('f11', 'app', 'asg', Lf, R); f('f12', 'asg', 'g7')
    f('f13', 'g7', 'rea', R, Lf, label='Trùng', lpos=(g.x(SY) + 30, g.y(9) - 22), lcolor=RED, lw=44)
    f('f14', 'g7', 'mg', label='Đủ', lpos=(g.x(SY) + 8, g.y(9) + 24), lcolor=GREEN, lw=26)
    f('f15', 'rea', 'mg', B, R, via=[(g.x(CA), g.y(10))])
    f('f16', 'mg', 'ne'); f('f17', 'ne', 'view', R, Lf); f('f18', 'view', 'sub'); f('f19', 'sub', 'e2')
    xs = g.x(SY) - 135
    f('f20', 'g7', 'ntf', Lf, Lf, via=[(xs, g.y(9)), (xs, g.y(12))], label='Chưa có template',
      lpos=(g.x(SY) - 140, g.y(9) - 22), lcolor=RED, lw=110)
    f('f21', 'ntf', 'e1')
    g.q('q4', CA, 4, 'Cần sửa?', dx=-130, w=80)
    g.q('q6', CH, 5, 'Duyệt?', dx=-90, w=60)
    legend(d, 30, g.bottom + 20, LEG)
    return d


def ad03():
    d = D('AD-03 Đánh giá Year-End')
    d.title(20, 10, 1300, 'AD-03. Đánh giá Year-End: tự đánh giá, L1 đánh giá, tính điểm (SP7)')
    L = ['EMPLOYEE', 'CAMPUS HR', 'SYSTEM', 'L1 MANAGER']
    g = G(d, L, [270, 270, 270, 470], 21)
    EM, CA, SY, LM = L
    g.start('s', EM, 0)
    g.gw('m0', EM, 1, mark='')
    g.task('e1', EM, 2, 'Tự đánh giá Year-End')
    g.gw('g1', EM, 3)
    g.task('es', EM, 4, 'Submit tự đánh giá')
    g.gw('g2', CA, 3)
    g.task('ext', CA, 2, 'Gia hạn (có lý do)')
    g.task('lk1', SY, 3, 'Khóa, self = 5B', sys=True)
    g.task('nm', SY, 4, 'Notify to Manager', sys=True)
    g.gw('m1', LM, 5, mark='')
    g.gw('g3', LM, 6)
    g.task('rate', LM, 7, 'L1 xem tự đánh giá', w=180, dx=-110)
    g.task('bk', LM, 7, 'Backup xem tự đánh giá', w=180, dx=110)
    g.gw('m2', LM, 8, mark='')
    g.gw('gn', LM, 9)
    g.task('nx', LM, 10, 'Nhận xét tự đánh giá của nhân viên')
    g.gw('mn', LM, 11, mark='')
    g.task('rg', LM, 12, 'Đánh giá Year-End từng KPI')
    g.gw('gr', LM, 13)
    g.task('ia', LM, 14, 'Nhập Achievement (Manager)')
    g.gw('mr', LM, 15, mark='')
    g.task('sel', LM, 16, 'Chọn mức theo rubric')
    g.gw('g4', LM, 17)
    g.task('ls', LM, 18, 'Submit L1 rating', w=190)
    g.task('lk2', SY, 17, 'Khóa, thiếu L1 rating', sys=True)
    g.end('e2', SY, 18)
    g.task('calc', SY, 19, 'Tính điểm Year-End', sys=True)
    g.end('e1x', SY, 20)
    f = d.flow
    f('f1', 's', 'm0'); f('f2', 'm0', 'e1'); f('f3', 'e1', 'g1')
    f('f4', 'g1', 'es', label='Yes', lpos=(g.x(EM) + 8, g.y(3) + 24), lcolor=GREEN, lw=32)
    f('f5', 'es', 'nm', R, Lf)
    f('f6', 'g1', 'g2', R, Lf, label='No', lpos=(g.x(EM) + 40, g.y(3) - 22), lcolor=RED, lw=26)
    f('f7', 'g2', 'ext', T, B, label='Yes', lpos=(g.x(CA) + 8, g.y(3) - 46), lcolor=GREEN, lw=32)
    f('f8', 'ext', 'm0', T, R, via=[(g.x(CA), g.y(1))], style=LOOP)
    f('f9', 'g2', 'lk1', R, Lf, label='No', lpos=(g.x(CA) + 40, g.y(3) - 22), lcolor=RED, lw=26)
    f('f10', 'lk1', 'm1', R, T, via=[(g.x(LM), g.y(3))])
    f('f11', 'nm', 'm1', B, Lf, via=[(g.x(SY), g.y(5))])
    f('f12', 'm1', 'g3')
    f('f13', 'g3', 'rate', Lf, T, via=[(g.x(LM, -110), g.y(6))], label='No', lpos=(g.x(LM) - 70, g.y(6) - 22),
      lcolor=RED, lw=26)
    f('f14', 'g3', 'bk', R, T, via=[(g.x(LM, 110), g.y(6))], label='Yes', lpos=(g.x(LM) + 40, g.y(6) - 22),
      lcolor=GREEN, lw=32)
    f('f15', 'rate', 'm2', B, Lf, via=[(g.x(LM, -110), g.y(8))])
    f('f16', 'bk', 'm2', B, R, via=[(g.x(LM, 110), g.y(8))])
    f('f17', 'm2', 'gn')
    xr = g.x(LM) + 160
    f('f18', 'gn', 'nx', label='Yes', lpos=(g.x(LM) + 8, g.y(9) + 24), lcolor=GREEN, lw=32)
    f('f19', 'gn', 'mn', R, R, via=[(xr, g.y(9)), (xr, g.y(11))], label='No', lpos=(g.x(LM) + 34, g.y(9) - 22),
      lcolor=RED, lw=26)
    f('f20', 'nx', 'mn'); f('f21', 'mn', 'rg'); f('f22', 'rg', 'gr')
    f('f23', 'gr', 'ia', label='Manual Input', lpos=(g.x(LM) + 8, g.y(13) + 24), lcolor='#333333', lw=86)
    f('f24', 'gr', 'mr', R, R, via=[(xr, g.y(13)), (xr, g.y(15))], label='Automation Input',
      lpos=(g.x(LM) + 34, g.y(13) - 22), lcolor='#333333', lw=110)
    f('f25', 'ia', 'mr'); f('f26', 'mr', 'sel'); f('f27', 'sel', 'g4')
    f('f28', 'g4', 'ls', label='Yes', lpos=(g.x(LM) + 8, g.y(17) + 24), lcolor=GREEN, lw=32)
    f('f29', 'g4', 'lk2', Lf, R, label='No', lpos=(g.x(LM) - 70, g.y(17) - 22), lcolor=RED, lw=26)
    f('f30', 'lk2', 'e2')
    f('f31', 'ls', 'calc', B, R, via=[(g.x(LM), g.y(19))]); f('f32', 'calc', 'e1x')
    g.q('q1', EM, 3, 'Submit đúng hạn?', dx=-125, w=110)
    g.q('q2', CA, 3, 'Gia hạn?', dx=-100, w=70)
    g.q('q3', LM, 6, 'L1 đã nghỉ việc?', dx=-200, w=120)
    g.q('qn', LM, 9, 'Nhận xét?', dx=-110, w=80)
    g.q('qr', LM, 13, 'Rating Data?', dx=-120, w=95)
    g.q('q4', LM, 17, 'Trước 15/12?', dx=-120, w=95)
    legend(d, 30, g.bottom + 20, LEG)
    return d


def ad04():
    d = D('AD-04 Chuẩn hóa và Publish kết quả')
    d.title(20, 10, 1100, 'AD-04. Chuẩn hóa và Publish kết quả của campus (SP8)')
    L = ['CORPORATE HR', 'SYSTEM', 'EMPLOYEE']
    g = G(d, L, [480, 320, 280], 14)
    CH, SY, EM = L
    g.start('s', CH, 0)
    g.task('c1', CH, 1, 'Xem Calibration Board')
    g.gw('m0', CH, 2, mark='')
    g.gw('g1', CH, 3)
    g.task('ca', CH, 4, 'Chọn mức cho campus, ghi lý do', w=190, dx=-110)
    g.task('cb', CH, 4, 'Chọn mức cho nhân viên, ghi lý do', w=190, dx=110)
    g.gw('m1', CH, 5, mark='')
    g.task('pv', CH, 6, 'Xem trước Post Norm')
    g.task('ap', CH, 7, 'Áp mức')
    g.task('rc', SY, 7, 'Re-Calculate Rating Score', sys=True)
    g.task('rv', CH, 8, 'Xem lại điểm sau chuẩn hóa')
    g.gw('g2', CH, 9)
    g.task('cf', CH, 10, 'Publish, xác nhận trong popup')
    g.task('p1', SY, 10, 'Khóa kết quả, status → Published', sys=True, w=230)
    g.task('p2', SY, 11, 'Lưu cài đặt chuẩn hóa', sys=True)
    g.task('p3', SY, 12, 'Gửi thông báo kết quả', sys=True)
    g.task('vw', EM, 12, 'Xem kết quả cuối', w=190)
    g.end('e', EM, 13)
    f = d.flow
    f('f1', 's', 'c1'); f('f2', 'c1', 'm0'); f('f3', 'm0', 'g1')
    f('f4', 'g1', 'ca', Lf, T, via=[(g.x(CH, -110), g.y(3))], label='Campus', lpos=(g.x(CH) - 90, g.y(3) - 22),
      lcolor='#333333', lw=56)
    f('f5', 'g1', 'cb', R, T, via=[(g.x(CH, 110), g.y(3))], label='Nhân viên', lpos=(g.x(CH) + 34, g.y(3) - 22),
      lcolor='#333333', lw=66)
    f('f6', 'ca', 'm1', B, Lf, via=[(g.x(CH, -110), g.y(5))]); f('f7', 'cb', 'm1', B, R, via=[(g.x(CH, 110), g.y(5))])
    f('f8', 'm1', 'pv'); f('f9', 'pv', 'ap'); f('f10', 'ap', 'rc', R, Lf)
    f('f11', 'rc', 'rv', B, R, via=[(g.x(SY), g.y(8))])
    f('f12', 'rv', 'g2')
    f('f13', 'g2', 'cf', label='Yes', lpos=(g.x(CH) + 8, g.y(9) + 24), lcolor=GREEN, lw=32)
    xl = g.left(CH) + 24
    f('lp', 'g2', 'm0', Lf, Lf, via=[(xl, g.y(9)), (xl, g.y(2))], style=LOOP, label='No',
      lpos=(g.x(CH) - 60, g.y(9) - 24), lcolor=ORANGE, lw=26)
    f('f14', 'cf', 'p1', R, Lf); f('f15', 'p1', 'p2'); f('f16', 'p2', 'p3'); f('f17', 'p3', 'vw', R, Lf)
    f('f18', 'vw', 'e')
    g.q('q2', CH, 9, 'Hài lòng?', w=80)
    legend(d, 30, g.bottom + 20, LEG)
    return d


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    for name, f in [('AD-01_Vong_doi_chu_ky', ad01), ('AD-02a_Template_Publish', ad02a),
                    ('AD-02b_Campus_Apply_giao_muc_tieu', ad02b), ('AD-03_Danh_gia_Year-End', ad03),
                    ('AD-04_Chuan_hoa_Publish', ad04)]:
        if len(sys.argv) > 2 and sys.argv[2] not in name:
            continue
        f().save(f'{OUT}/{name}.drawio')
