"""Activity AD-SP1 .. AD-SP6: một hình cho mỗi sub-process, bám bước của Buiness Docs/drawio/SP*.drawio, thêm lane SYSTEM
và nhánh theo BR (gốc ghi ở README). SP7, SP8 đã có ở AD-03, AD-04. Swimlane dọc, không ghi chú trên hình.
Chạy: python ad_sp.py ../activity [lọc]; phải in "0 lỗi soát"."""
import sys
from dio import D, LOOP, legend
from ad import G, LEG, R, Lf, T, B, GREEN, RED, ORANGE

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


def yes(g, lane, r, dx=0):
    return dict(label='Yes', lpos=(g.x(lane, dx) + 8, g.y(r) + 24), lcolor=GREEN, lw=32)


# ---------------------------------------------------------------- SP1
def adsp1():
    d = D('AD-SP1 Thiết lập master data')
    d.title(20, 10, 1000, 'AD-SP1. Thiết lập master data: policy, KRA - KPI, template, rubric và Publish (SP1)')
    L = ['CORPORATE HR', 'SYSTEM']
    g = G(d, L, [480, 380], 15)
    CH, SY = L
    g.start('s', CH, 0)
    g.task('p', CH, 1, 'Tạo và kích hoạt Appraisal Policy', w=230)
    g.start('s2', SY, 0)
    g.task('nt', SY, 1, 'Báo Corporate HR: Nhân viên chưa có template (từ SP3)', sys=True, w=250)
    g.gw('m1', CH, 2, mark='')
    g.task('kpi', CH, 3, 'Tạo KRA - KPI Library (Draft → Active)', w=230)
    g.gw('m2', CH, 4, mark='')
    g.task('tpl', CH, 5, 'Tạo / sửa template: chức danh, Cơ sở áp dụng, KRA - KPI, trọng số', w=270)
    g.task('rub0', SY, 5, 'Sinh rubric chung và default rubric 10 mức', sys=True, w=240)
    g.gw('g1', CH, 7)
    g.task('cus', CH, 8, 'Customize range / mô tả rubric từng KPI', w=190, dx=110)
    g.task('vc', CH, 9, 'Xem rubric đã customize', w=190, dx=110)
    g.task('vd', CH, 8, 'Xem default rubric', w=180, dx=-110)
    g.gw('m3', CH, 10, mark='')
    g.task('pb', CH, 11, 'Bấm Publish template')
    g.task('chk', SY, 11, 'Kiểm tra điều kiện publish', sys=True)
    g.gw('g2', SY, 12)
    g.task('ok', SY, 13, 'Template → Published, campus áp dụng → New', sys=True, w=250)
    g.end('e', SY, 14)
    f = d.flow
    f('f1', 's', 'p'); f('f2', 'p', 'm1'); f('f2b', 's2', 'nt')
    f('f3', 'nt', 'm1', B, R, via=[(g.x(SY), g.y(2))])
    f('f4', 'm1', 'kpi'); f('f5', 'kpi', 'm2'); f('f6', 'm2', 'tpl'); f('f7', 'tpl', 'rub0', R, Lf)
    f('f8', 'rub0', 'g1', B, T, via=[(g.x(SY), g.y(6)), (g.x(CH), g.y(6))])
    f('f9', 'g1', 'cus', R, T, via=[(g.x(CH, 110), g.y(7))], label='Yes', lpos=(g.x(CH) + 34, g.y(7) - 22),
      lcolor=GREEN, lw=32)
    f('f10', 'g1', 'vd', Lf, T, via=[(g.x(CH, -110), g.y(7))], label='No', lpos=(g.x(CH) - 70, g.y(7) - 22),
      lcolor=RED, lw=26)
    f('f11', 'cus', 'vc')
    f('f12', 'vc', 'm3', B, R, via=[(g.x(CH, 110), g.y(10))])
    f('f13', 'vd', 'm3', B, Lf, via=[(g.x(CH, -110), g.y(10))])
    f('f14', 'm3', 'pb'); f('f15', 'pb', 'chk', R, Lf); f('f16', 'chk', 'g2')
    f('f17', 'g2', 'ok', **yes(g, SY, 12)); f('f18', 'ok', 'e')
    xl = g.left(CH) + 22
    f('lp', 'g2', 'm2', Lf, Lf, via=[(xl, g.y(12)), (xl, g.y(4))], style=LOOP, label='No',
      lpos=(g.x(SY) - 70, g.y(12) - 24), lcolor=ORANGE, lw=26)
    g.q('q1', CH, 7, 'Customize rubric?', dx=24, w=130)
    g.q('q2', SY, 12, 'Đủ điều kiện?', w=110)
    legend(d, 30, g.bottom + 20, LEG, gap=14)
    return d


# ---------------------------------------------------------------- SP2
def adsp2():
    d = D('AD-SP2 Chu kỳ và cấu hình cấp campus')
    d.title(20, 10, 1200, 'AD-SP2. Mở chu kỳ, cấu hình template cấp campus, đề xuất và duyệt (SP2)')
    L = ['CORPORATE HR', 'SYSTEM', 'CAMPUS HR']
    g = G(d, L, [300, 500, 420], 17)
    CH, SY, CA = L
    M, S = 90, -110
    g.start('s', CA, 0)
    g.task('cy', CA, 1, 'Tạo / clone Appraisal Cycle')
    g.task('ac', CA, 2, 'Kích hoạt chu kỳ')
    g.gw('gp', SY, 2, dx=M)
    g.task('np', SY, 2, 'Báo Corporate HR: Chưa có Appraisal Policy để kích hoạt chu kỳ', sys=True, w=190, h=76, dx=S)
    g.end('e0', SY, 3, dx=S)
    g.task('lk', SY, 3, 'Chốt policy; template Published áp campus → New', sys=True, w=220, dx=M)
    g.gw('mr', CA, 4, mark='')
    g.task('vw', CA, 5, 'Xem template của campus')
    g.gw('g1', CA, 6)
    g.gw('m8', CA, 7, mark='')
    g.task('pr', CA, 8, 'Đề xuất sửa KRA - KPI, trọng số, rubric', w=220)
    g.task('sd', CA, 9, 'Send for Approval')
    g.task('nn', SY, 9, 'Báo Corporate HR: Có yêu cầu sửa đổi mới', sys=True, w=220, dx=M)
    g.gw('g2', SY, 10, dx=M)
    g.gw('g3', CH, 10)
    g.task('wd', CA, 10, 'Withdraw yêu cầu')
    g.end('e1', CA, 11)
    g.task('ar', SY, 11, 'Tự Rejected ở ngày khóa, báo Campus HR', sys=True, w=220, dx=M)
    g.end('e2', SY, 12, dx=M)
    g.task('rj', CH, 8, 'Từ chối, ghi lý do', w=180)
    g.task('nr', SY, 7, 'Báo Campus HR: Yêu cầu bị từ chối', sys=True, w=220, dx=S + 20)
    g.task('apv', CH, 12, 'Duyệt yêu cầu', w=180)
    g.task('na', SY, 13, 'Báo Campus HR: Yêu cầu được duyệt', sys=True, w=220, dx=S + 20)
    g.gw('ma', CA, 14, mark='')
    g.task('ap', CA, 15, 'Apply template cho campus')
    g.task('as', SY, 15, 'Tự giao mục tiêu (sang SP3)', sys=True, w=220, dx=M)
    g.end('e3', SY, 16, dx=M)
    f = d.flow
    f('f1', 's', 'cy'); f('f2', 'cy', 'ac'); f('f3', 'ac', 'gp', Lf, R)
    f('f4', 'gp', 'np', Lf, R, label='No', lpos=(g.x(SY, M) - 66, g.y(2) - 22), lcolor=RED, lw=26)
    f('f5', 'np', 'e0')
    f('f6', 'gp', 'lk', **yes(g, SY, 2, M))
    f('f7', 'lk', 'mr', R, T, via=[(g.x(CA), g.y(3))])
    f('f8', 'mr', 'vw'); f('f9', 'vw', 'g1'); f('f10', 'g1', 'm8', **yes(g, CA, 6))
    xr = g.x(CA) + 150
    f('f11', 'g1', 'ma', R, R, via=[(xr, g.y(6)), (xr, g.y(14))], label='No', lpos=(g.x(CA) + 34, g.y(6) - 22),
      lcolor=RED, lw=26)
    f('f12', 'm8', 'pr'); f('f13', 'pr', 'sd'); f('f14', 'sd', 'nn', Lf, R); f('f15', 'nn', 'g2')
    f('f16', 'g2', 'g3', Lf, R, label='Corporate HR xử lý', lpos=(g.x(SY, M) - 152, g.y(10) - 22), lcolor='#333333',
      lw=124)
    f('f17', 'g2', 'wd', R, Lf, label='Withdraw', lpos=(g.x(SY, M) + 30, g.y(10) - 22), lcolor='#333333', lw=62)
    f('f18', 'wd', 'e1')
    f('f19', 'g2', 'ar', label='Tới ngày khóa', lpos=(g.x(SY, M) + 8, g.y(10) + 24), lcolor='#333333', lw=92)
    f('f20', 'ar', 'e2')
    f('f21', 'g3', 'rj', T, B, label='Reject', lpos=(g.x(CH) + 8, g.y(10) - 50), lcolor=ORANGE, lw=48)
    f('f22', 'rj', 'nr', T, Lf, via=[(g.x(CH), g.y(7))], style=LOOP)
    f('f23', 'nr', 'm8', R, Lf, style=LOOP)
    f('f24', 'g3', 'apv', label='Approve', lpos=(g.x(CH) + 8, g.y(10) + 24), lcolor=GREEN, lw=60)
    f('f25', 'apv', 'na', B, Lf, via=[(g.x(CH), g.y(13))])
    f('f26', 'na', 'ma', R, T, via=[(g.x(CA), g.y(13))])
    f('f27', 'ma', 'ap'); f('f28', 'ap', 'as', Lf, R); f('f29', 'as', 'e3')
    g.q('qp', SY, 2, 'Có policy Active?', dx=M + 24, w=120)
    g.q('q1', CA, 6, 'Sửa hoặc giữ giá trị cũ?', dx=-185, w=165)
    g.q('q2', SY, 10, 'Kết quả yêu cầu?', dx=M + 24, w=120)
    g.q('q3', CH, 10, 'Duyệt?', dx=-100, w=60)
    legend(d, 30, g.bottom + 20, LEG)
    return d


# ---------------------------------------------------------------- SP3
def adsp3():
    d = D('AD-SP3 Giao mục tiêu và kiểm tra')
    d.title(20, 10, 1200, 'AD-SP3. Giao mục tiêu và kiểm tra kết quả giao (SP3)')
    L = ['SYSTEM', 'CAMPUS HR', 'EMPLOYEE']
    g = G(d, L, [500, 320, 300], 10)
    SY, CA, EM = L
    M, S = 90, -140
    g.start('s1', CA, 0)
    g.start('s3', SY, 0, dx=S)
    g.task('rem', SY, 1, 'Nhắc Campus HR Apply template', sys=True, w=180, dx=S)
    g.gw('ma', CA, 1, mark='')
    g.task('ap', CA, 2, 'Apply template cho campus')
    g.start('s2', SY, 2, dx=M)
    g.task('hr', SY, 3, 'Nhận nhân viên mới từ HRMS (tới 31/07)', sys=True, w=230, dx=M)
    g.gw('m1', SY, 4, dx=M, mark='')
    g.task('asg', SY, 5, 'Automatically Assign Goal', sys=True, w=220, dx=M)
    g.gw('g1', SY, 6, dx=M)
    g.task('re', CA, 6, 'Manually Re-Assign Goal')
    g.task('no', SY, 6, 'Báo Corporate HR, Campus HR: Nhân viên chưa có template', sys=True, w=180, h=76, dx=S)
    g.end('e1', SY, 7, dx=S)
    g.gw('m2', SY, 7, dx=M, mark='')
    g.task('ne', SY, 8, 'Notify Employee: Đã giao mục tiêu', sys=True, w=220, dx=M)
    g.task('vw', EM, 8, 'Xem mục tiêu (sang SP4)', w=190)
    g.end('e2', EM, 9)
    f = d.flow
    f('f1', 's1', 'ma'); f('f2', 's3', 'rem'); f('f3', 'rem', 'ma', R, Lf); f('f4', 'ma', 'ap')
    f('f5', 's2', 'hr'); f('f6', 'hr', 'm1'); f('f7', 'ap', 'm1', B, R, via=[(g.x(CA), g.y(4))])
    f('f8', 'm1', 'asg'); f('f9', 'asg', 'g1')
    f('f10', 'g1', 're', R, Lf, label='Trùng template', lpos=(g.x(SY, M) + 30, g.y(6) - 22), lcolor=RED, lw=100)
    f('f11', 'g1', 'no', Lf, R, label='Chưa có template', lpos=(g.x(SY, M) - 140, g.y(6) - 22), lcolor=RED, lw=112)
    f('f12', 'no', 'e1')
    f('f13', 'g1', 'm2', label='Đủ', lpos=(g.x(SY, M) + 8, g.y(6) + 24), lcolor=GREEN, lw=26)
    f('f14', 're', 'm2', B, R, via=[(g.x(CA), g.y(7))])
    f('f15', 'm2', 'ne'); f('f16', 'ne', 'vw', R, Lf); f('f17', 'vw', 'e2')
    g.q('q1', SY, 6, 'Kết quả giao?', dx=M - 130, w=100)
    legend(d, 30, g.bottom + 20, LEG)
    return d


# ---------------------------------------------------------------- SP4
def adsp4():
    d = D('AD-SP4 Xem và nộp mục tiêu')
    d.title(20, 10, 1000, 'AD-SP4. Nhân viên xem và nộp mục tiêu, áp lại trong cửa sổ điều chỉnh (SP4)')
    L = ['EMPLOYEE', 'SYSTEM']
    g = G(d, L, [360, 500], 10)
    EM, SY = L
    M, S = -70, 130
    g.start('s', EM, 0)
    g.task('cy', EM, 1, 'Chọn chu kỳ hiện tại')
    g.gw('m1', EM, 2, mark='')
    g.task('vg', EM, 3, 'Xem mục tiêu được giao')
    g.task('vr', EM, 4, 'Xem rubric từng KPI')
    g.gw('m2', EM, 5, mark='')
    g.gw('g1', EM, 6)
    g.task('rm', SY, 6, 'Nhắc nộp mục tiêu; quá hạn Submit lại thì báo cả Campus HR', sys=True, w=240, dx=M)
    g.task('sb', EM, 7, 'Submit mục tiêu')
    g.gw('g2', SY, 8, dx=M)
    g.task('ra', SY, 8, 'Áp lại goal sheet, báo nhân viên và L1', sys=True, w=180, dx=S)
    g.end('e', SY, 9, dx=M)
    f = d.flow
    f('f1', 's', 'cy'); f('f2', 'cy', 'm1'); f('f3', 'm1', 'vg'); f('f4', 'vg', 'vr'); f('f5', 'vr', 'm2')
    f('f6', 'm2', 'g1'); f('f7', 'g1', 'sb', **yes(g, EM, 6))
    f('f8', 'g1', 'rm', R, Lf, label='No', lpos=(g.x(EM) + 34, g.y(6) - 22), lcolor=RED, lw=26)
    f('f9', 'rm', 'm2', T, R, via=[(g.x(SY, M), g.y(5))], style=LOOP)
    f('f10', 'sb', 'g2', B, Lf, via=[(g.x(EM), g.y(8))])
    f('f11', 'g2', 'e', label='No', lpos=(g.x(SY, M) + 8, g.y(8) + 24), lcolor=RED, lw=26)
    f('f12', 'g2', 'ra', R, Lf, label='Yes', lpos=(g.x(SY, M) + 30, g.y(8) - 22), lcolor=GREEN, lw=32)
    f('f13', 'ra', 'm1', T, R, via=[(g.x(SY, S), g.y(2))], style=LOOP)
    g.q('q1', EM, 6, 'Submit đúng hạn?', dx=-150, w=120)
    g.q('q2', SY, 8, 'Goal sheet bị áp lại?', dx=M - 174, w=150)
    legend(d, 30, g.bottom + 20, LEG)
    return d


# ---------------------------------------------------------------- SP5
def adsp5():
    d = D('AD-SP5 Mid-Year tự đánh giá và trao đổi')
    d.title(20, 10, 1100, 'AD-SP5. Mid-Year: nhân viên tự đánh giá và trao đổi comment với L1 (SP5)')
    L = ['EMPLOYEE', 'SYSTEM', 'L1 MANAGER']
    g = G(d, L, [340, 320, 400], 12)
    EM, SY, LM = L
    g.start('s', EM, 0)
    g.gw('m0', EM, 1, mark='')
    g.task('sf', EM, 2, 'Tự đánh giá Mid-Year từng KPI, điền Tổng kết', w=230)
    g.gw('g1', EM, 3)
    g.task('rm', SY, 3, 'Nhắc tự đánh giá Mid-Year', sys=True, w=210)
    g.task('sb', EM, 4, 'Submit tự đánh giá Mid-Year', w=210)
    g.task('nm', SY, 4, 'Báo L1: Nhân viên đã tự đánh giá Mid-Year', sys=True, w=230)
    g.gw('mL', LM, 5, mark='')
    g.task('vw', LM, 6, 'Xem tự đánh giá của nhân viên', w=210)
    g.gw('g2', LM, 7)
    g.end('e1', LM, 7, dx=110)
    g.task('cm', LM, 8, 'Comment chung hoặc trên từng KPI', w=210)
    g.task('n1', SY, 8, 'Báo người còn lại: Comment Mid-Year mới', sys=True, w=230)
    g.task('ve', EM, 9, 'Xem comment của L1', w=210)
    g.gw('g3', EM, 10)
    g.end('e2', EM, 10, dx=-110)
    g.task('rp', EM, 11, 'Trả lời, thả cảm xúc, đính kèm file', w=210)
    g.task('n2', SY, 11, 'Báo người còn lại: Comment Mid-Year mới', sys=True, w=230)
    f = d.flow
    f('f1', 's', 'm0'); f('f2', 'm0', 'sf'); f('f3', 'sf', 'g1'); f('f4', 'g1', 'sb', **yes(g, EM, 3))
    f('f5', 'g1', 'rm', R, Lf, label='No', lpos=(g.x(EM) + 34, g.y(3) - 22), lcolor=RED, lw=26)
    f('f6', 'rm', 'm0', T, R, via=[(g.x(SY), g.y(1))], style=LOOP)
    f('f7', 'sb', 'nm', R, Lf); f('f8', 'nm', 'mL', R, T, via=[(g.x(LM), g.y(4))])
    f('f9', 'mL', 'vw'); f('f10', 'vw', 'g2'); f('f11', 'g2', 'cm', **yes(g, LM, 7))
    f('f12', 'g2', 'e1', R, Lf, label='No', lpos=(g.x(LM) + 30, g.y(7) - 22), lcolor=RED, lw=26)
    f('f13', 'cm', 'n1', Lf, R); f('f14', 'n1', 've', Lf, T, via=[(g.x(EM), g.y(8))])
    f('f15', 've', 'g3'); f('f16', 'g3', 'rp', **yes(g, EM, 10))
    f('f17', 'g3', 'e2', Lf, R, label='No', lpos=(g.x(EM) - 58, g.y(10) - 22), lcolor=RED, lw=26)
    f('f18', 'rp', 'n2', R, Lf)
    xr = g.x(LM) + 165
    f('lp', 'n2', 'mL', R, R, via=[(xr, g.y(11)), (xr, g.y(5))], style=LOOP)
    g.q('q1', EM, 3, 'Submit?', dx=-100, w=70)
    g.q('q2', LM, 7, 'Comment?', dx=-120, w=80)
    g.q('q3', EM, 10, 'Trả lời?', dx=24, w=70)
    legend(d, 30, g.bottom + 20, LEG)
    return d


# ---------------------------------------------------------------- SP6
def adsp6():
    d = D('AD-SP6 Mid-Year L1 đánh giá và đóng Mid-Year')
    d.title(20, 10, 1200, 'AD-SP6. Mid-Year: L1 đánh giá, trao đổi comment và đóng Mid-Year 31/07 (SP6)')
    L = ['L1 MANAGER', 'SYSTEM', 'EMPLOYEE']
    g = G(d, L, [400, 600, 340], 21)
    LM, SY, EM = L
    M, S = -80, 130
    g.start('s', LM, 0)
    g.gw('m0', LM, 1, mark='')
    g.task('rt', LM, 2, 'Đánh giá Mid-Year từng KPI: Achievement, mức theo rubric, Tổng kết', w=270)
    g.gw('g1', LM, 3)
    g.task('rm', SY, 3, 'Nhắc L1 đánh giá Mid-Year', sys=True, w=210)
    g.task('sb', LM, 4, 'Submit L1 rating Mid-Year', w=210)
    g.task('ne', SY, 4, 'Báo nhân viên: L1 đã đánh giá Mid-Year', sys=True, w=240)
    g.gw('mE', EM, 5, mark='')
    g.task('vw', EM, 6, 'Xem đánh giá của L1, bảng Kết quả Mid-Year', w=230)
    g.gw('g2', EM, 7)
    g.end('e1', EM, 7, dx=100)
    g.task('cm', EM, 8, 'Comment chung hoặc trên từng KPI', w=210)
    g.task('n1', SY, 8, 'Báo người còn lại: Comment Mid-Year mới', sys=True, w=240)
    g.task('vc', LM, 9, 'Xem comment của nhân viên', w=210)
    g.gw('g3', LM, 10)
    g.end('e2', LM, 10, dx=-110)
    g.task('rp', LM, 11, 'Trả lời, thả cảm xúc, đính kèm file', w=210)
    g.task('n2', SY, 11, 'Báo người còn lại: Comment Mid-Year mới', sys=True, w=240)
    g.start('sc', SY, 13, dx=M)
    g.task('cl', SY, 14, 'Hết 31/07: đóng Mid-Year, khóa rating', sys=True, w=240, dx=M)
    g.gw('ga', SY, 15, dx=M)
    g.task('ns', SY, 15, 'Nộp mục tiêu thay nhân viên (mục tiêu đang giao)', sys=True, w=180, h=76, dx=S)
    g.gw('mA', SY, 16, dx=M, mark='')
    g.gw('gf', SY, 17, dx=M)
    g.task('fl', SY, 17, 'Gắn cờ Mid-Year chưa hoàn tất', sys=True, w=180, dx=S)
    g.gw('mF', SY, 18, dx=M, mark='')
    g.task('mc', SY, 19, 'Goal sheet → Mid-Year Completed', sys=True, w=240, dx=M)
    g.end('e3', SY, 20, dx=M)
    f = d.flow
    f('f1', 's', 'm0'); f('f2', 'm0', 'rt'); f('f3', 'rt', 'g1'); f('f4', 'g1', 'sb', **yes(g, LM, 3))
    f('f5', 'g1', 'rm', R, Lf, label='No', lpos=(g.x(LM) + 34, g.y(3) - 22), lcolor=RED, lw=26)
    f('f6', 'rm', 'm0', T, R, via=[(g.x(SY), g.y(1))], style=LOOP)
    f('f7', 'sb', 'ne', R, Lf); f('f8', 'ne', 'mE', R, T, via=[(g.x(EM), g.y(4))])
    f('f9', 'mE', 'vw'); f('f10', 'vw', 'g2'); f('f11', 'g2', 'cm', **yes(g, EM, 7))
    f('f12', 'g2', 'e1', R, Lf, label='No', lpos=(g.x(EM) + 26, g.y(7) - 22), lcolor=RED, lw=26)
    f('f13', 'cm', 'n1', Lf, R); f('f14', 'n1', 'vc', Lf, T, via=[(g.x(LM), g.y(8))])
    f('f15', 'vc', 'g3'); f('f16', 'g3', 'rp', **yes(g, LM, 10))
    f('f17', 'g3', 'e2', Lf, R, label='No', lpos=(g.x(LM) - 58, g.y(10) - 22), lcolor=RED, lw=26)
    f('f18', 'rp', 'n2', R, Lf)
    xr = g.x(EM) + 145
    f('lp', 'n2', 'mE', R, R, via=[(xr, g.y(11)), (xr, g.y(5))], style=LOOP)
    f('c1', 'sc', 'cl'); f('c2', 'cl', 'ga')
    f('c3', 'ga', 'ns', R, Lf, label='Yes', lpos=(g.x(SY, M) + 30, g.y(15) - 22), lcolor=GREEN, lw=32)
    f('c4', 'ns', 'mA', B, R, via=[(g.x(SY, S), g.y(16))])
    f('c5', 'ga', 'mA', label='No', lpos=(g.x(SY, M) + 8, g.y(15) + 24), lcolor=RED, lw=26)
    f('c6', 'mA', 'gf')
    f('c7', 'gf', 'fl', R, Lf, label='Yes', lpos=(g.x(SY, M) + 30, g.y(17) - 22), lcolor=GREEN, lw=32)
    f('c8', 'fl', 'mF', B, R, via=[(g.x(SY, S), g.y(18))])
    f('c9', 'gf', 'mF', label='No', lpos=(g.x(SY, M) + 8, g.y(17) + 24), lcolor=RED, lw=26)
    f('c10', 'mF', 'mc'); f('c11', 'mc', 'e3')
    g.q('q1', LM, 3, 'Submit?', dx=-100, w=70)
    g.q('q2', EM, 7, 'Comment?', dx=-120, w=80)
    g.q('q3', LM, 10, 'Trả lời?', dx=24, w=70)
    g.q('qa', SY, 15, 'Còn goal sheet Assigned?', dx=M - 194, w=170)
    g.q('qf', SY, 17, 'Thiếu self hoặc L1 rating?', dx=M - 199, w=175)
    legend(d, 30, g.bottom + 20, LEG)
    return d


ALL = [('AD-SP1_Master_data', adsp1), ('AD-SP2_Chu_ky_cau_hinh_campus', adsp2), ('AD-SP3_Giao_muc_tieu', adsp3),
       ('AD-SP4_Nop_muc_tieu', adsp4), ('AD-SP5_Mid-Year_tu_danh_gia', adsp5), ('AD-SP6_Mid-Year_L1_dong', adsp6)]

if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    for name, fn in ALL:
        if len(sys.argv) > 2 and sys.argv[2] not in name:
            continue
        fn().save(f'{OUT}/{name}.drawio')
