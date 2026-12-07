"""State diagram ST-01 .. ST-11 cho 11 entity của spec/statuses.yaml. Trạng thái = hình bo góc (d.task), chuyển = d.flow
có nhãn sự kiện ngắn ("sự kiện / thông báo" khi chuyển kèm thông báo). Guard, actor, BR ghi ở README, không đặt lên hình.
Chạy: python st.py ../state [lọc]; phải in "0 lỗi soát"."""
import sys
from dio import D, V, legend

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
W, H = 200, 56
R, Lf, T, B = (1, 0.5), (0, 0.5), (0.5, 0), (0.5, 1)
DARK = '#333333'
LEG = [('start_end', 'Bắt đầu / kết thúc'), ('task', 'Trạng thái')]


def lw(s):
    return len(s) * 12 * 0.56 + 12


def st(d, id, x, y, text, w=W, h=H):
    return d.task(id, x, y, w, h, text)


def ev(d, id, a, b, exit=R, entry=Lf, via=(), label=None, lpos=None, w=None):
    d.flow(id, a, b, exit=exit, entry=entry, via=via, label=label, lpos=lpos, lcolor=DARK, lw=w or (lw(label) if label else None))


def comp(d, id, x, y, w, h, text):
    """Trạng thái hợp thành (composite): khung bo góc nét đứt, tên ở góc trái trên; là đỉnh để vẽ chuyển từ biên."""
    return d.add(V(id, x, y, w, h, text, 'rounded=1;arcSize=3;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#888888;dashed=1;'
                   'verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontSize=13;fontStyle=1;fontColor=#555555;',
                   'rect', obstacle=False))


def hist(d, id, cx, cy, r=16):
    """Shallow history (H): quay về trạng thái ngay trước đó."""
    return d.add(V(id, cx - r, cy - r, 2 * r, 2 * r, 'H', 'ellipse;html=1;fillColor=#ffffff;strokeColor=#333333;strokeWidth=1.5;'
                   'fontSize=13;fontStyle=1;', 'start', fs=13))


def foot(d, y, x=30):
    legend(d, x, y, LEG)


# ---------------------------------------------------------------- ST-01 KPI
def st01():
    d = D('ST-01 KPI')
    d.title(20, 8, 900, 'ST-01. Sơ đồ trạng thái KPI')
    d.start('s', 60, 200, label='')
    st(d, 'dr', 180, 172, 'Draft')
    st(d, 'ac', 560, 172, 'Active')
    st(d, 'in', 940, 172, 'Inactive')
    ev(d, 't1', 's', 'dr', label='Tạo KPI', lpos=(88, 176), w=70)
    ev(d, 't2', 'dr', 'ac', label='Kích hoạt', lpos=(420, 176))
    ev(d, 't3', 'ac', 'in', (0.75, 0), (0.25, 0), via=[(710, 110), (990, 110)], label='Tắt (Inactive)', lpos=(790, 84))
    ev(d, 't4', 'in', 'ac', (0.25, 1), (0.75, 1), via=[(990, 290), (710, 290)], label='Bật lại', lpos=(820, 296))
    foot(d, 350)
    return d


# ---------------------------------------------------------------- ST-02 KRA
def st02():
    d = D('ST-02 KRA')
    d.title(20, 8, 800, 'ST-02. Sơ đồ trạng thái KRA')
    d.start('s', 60, 200, label='')
    st(d, 'ac', 220, 172, 'Active')
    st(d, 'in', 600, 172, 'Inactive')
    ev(d, 't1', 's', 'ac', label='Tạo KRA', lpos=(96, 176), w=70)
    ev(d, 't2', 'ac', 'in', (0.75, 0), (0.25, 0), via=[(370, 110), (650, 110)], label='Tắt (Inactive)', lpos=(450, 84))
    ev(d, 't3', 'in', 'ac', (0.25, 1), (0.75, 1), via=[(650, 290), (370, 290)], label='Bật lại', lpos=(480, 296))
    foot(d, 350)
    return d


# ---------------------------------------------------------------- ST-03 Template
def st03():
    d = D('ST-03 Template')
    d.title(20, 8, 1000, 'ST-03. Sơ đồ trạng thái Template (bản gốc)')
    d.start('s', 60, 200, label='')
    st(d, 'dr', 180, 172, 'Draft')
    st(d, 'pb', 560, 172, 'Published')
    st(d, 're', 940, 172, 'Revoked')
    d.end('e1', 280, 400, label='')
    d.end('e2', 1090, 400, label='')
    ev(d, 't1', 's', 'dr', label='Tạo', lpos=(92, 176), w=40)
    ev(d, 't2', 'dr', 'pb', label='Publish', lpos=(430, 176))
    ev(d, 't3', 'pb', 're', (0.75, 0), (0.25, 0), via=[(710, 110), (990, 110)], label='Revoke', lpos=(820, 84))
    ev(d, 't4', 're', 'pb', (0.25, 1), (0.75, 1), via=[(990, 290), (710, 290)], label='Publish lại (version + 1)',
       lpos=(752, 296))
    ev(d, 't5', 'dr', 'e1', B, T, label='Xóa', lpos=(290, 290), w=40)
    ev(d, 't6', 're', 'e2', (0.75, 1), T, label='Xóa', lpos=(1100, 290), w=40)
    foot(d, 460)
    return d


# ---------------------------------------------------------------- ST-04 Rubric
def st04():
    d = D('ST-04 Rubric')
    d.title(20, 8, 1000, 'ST-04. Sơ đồ trạng thái Rubric')
    d.start('s', 60, 230, label='')
    st(d, 'df', 260, 202, 'Default')
    st(d, 'cu', 760, 202, 'Customized')
    ev(d, 't1', 's', 'df', label='Tạo template / KPI line', lpos=(88, 206), w=160)
    ev(d, 't2', 'df', 'cu', label='Lưu sửa rubric', lpos=(540, 206))
    ev(d, 't3', 'df', 'cu', (0.75, 0), (0.25, 0), via=[(410, 120), (810, 120)], label='Apply bản campus đã duyệt',
       lpos=(520, 94))
    ev(d, 't4', 'cu', 'df', (0.25, 1), (0.75, 1), via=[(810, 340), (410, 340)], label='Reset cả range và mô tả',
       lpos=(528, 346))
    ev(d, 't5', 'cu', 'cu', (1, 0.3), (0.85, 0), via=[(1010, 218.8), (1010, 150), (930, 150)], label='Reset một phần',
       lpos=(1020, 170))
    foot(d, 400)
    return d


# ---------------------------------------------------------------- ST-05 Campus Template
def st05():
    d = D('ST-05 Campus Template')
    d.title(20, 8, 1300, 'ST-05. Sơ đồ trạng thái Campus Template (template ở một campus trong một chu kỳ)')
    comp(d, 'po', 100, 130, 960, 690, 'Template đang Published')
    comp(d, 'ci', 190, 190, 800, 380, 'Không có yêu cầu đang chờ')
    d.start('s', 90, 80, label='')
    st(d, 'nw', 490, 220, 'New')
    st(d, 'ap', 490, 380, 'Applied')
    st(d, 'ok', 240, 380, 'Approved', w=180)
    st(d, 'rj', 800, 380, 'Rejected', w=170)
    hist(d, 'h', 330, 520)
    st(d, 'wa', 470, 680, 'Waiting Approval', w=240)
    st(d, 'rv', 1220, 447, 'Revoked', w=170)
    ev(d, 't0', 's', 'nw', R, (0.25, 0), via=[(540, 80)], label='Publish / kích hoạt chu kỳ', lpos=(120, 56))
    ev(d, 'ta1', 'nw', 'ap', B, T, label='Apply', lpos=(598, 318), w=50)
    ev(d, 'ta2', 'ok', 'ap', R, (0, 0.5), label='Apply', lpos=(420, 384), w=50)
    ev(d, 'ta3', 'rj', 'ap', Lf, (1, 0.5), label='Apply', lpos=(722, 384), w=50)
    ev(d, 'ta4', 'ap', 'ap', (0.75, 1), (0.25, 1), via=[(640, 480), (540, 480)], label='Apply', lpos=(566, 486), w=50)
    ev(d, 'tg', 'ci', 'wa', (0.5, 1), T, label='Gửi duyệt / báo Corporate HR', lpos=(600, 610))
    ev(d, 'tw', 'wa', 'h', Lf, B, via=[(330, 708)], label='Withdraw', lpos=(256, 600), w=70)
    ev(d, 'tok', 'wa', 'ok', (0.25, 1), B, via=[(530, 780), (150, 780), (150, 470), (330, 470)],
       label='Approve / báo Campus HR', lpos=(200, 786))
    ev(d, 'trj', 'wa', 'rj', R, B, via=[(885, 708)], label='Reject / báo Campus HR', lpos=(740, 714))
    ev(d, 'trj2', 'wa', 'rj', (0.75, 1), (0.8, 1), via=[(650, 790), (960, 790), (960, 470), (936, 470)],
       label='Tới ngày khóa / báo Campus HR', lpos=(700, 796))
    ev(d, 'trv', 'po', 'rv', (1, 0.5), Lf, label='Revoke template', lpos=(1090, 450), w=110)
    ev(d, 'tnw', 'rv', 'nw', T, (0.75, 0), via=[(1305, 100), (640, 100)], label='Publish lại', lpos=(1180, 76), w=80)
    foot(d, 860)
    return d


# ---------------------------------------------------------------- ST-06 Campus Request
def st06():
    d = D('ST-06 Campus Request')
    d.title(20, 8, 1200, 'ST-06. Sơ đồ trạng thái yêu cầu sửa đổi của campus (Campus Request)')
    d.start('s', 60, 320, label='')
    st(d, 'wa', 320, 280, 'Waiting Approval', w=230, h=80)
    st(d, 'ok', 860, 100, 'Approved')
    st(d, 'rj', 860, 280, 'Rejected', h=80)
    st(d, 'wd', 860, 480, 'Withdrawn', h=80)
    for i, t in enumerate(['ok', 'rj', 'wd']):
        v = d.vs[t]
        d.end(f'e{i}', 1200, v.cy, label='')
        ev(d, f'te{i}', t, f'e{i}')
    ev(d, 't0', 's', 'wa', label='Gửi duyệt / báo Corporate HR', lpos=(92, 296), w=200)
    ev(d, 't1', 'wa', 'ok', (0.75, 0), Lf, via=[(492.5, 128)], label='Approve / báo Campus HR', lpos=(580, 104))
    ev(d, 't2', 'wa', 'rj', (1, 0.3), (0, 0.3), label='Reject / báo Campus HR (kèm lý do)', lpos=(570, 278))
    ev(d, 't3', 'wa', 'rj', (1, 0.7), (0, 0.7), label='Tới ngày khóa / báo Campus HR', lpos=(582, 342))
    ev(d, 't4', 'wa', 'wd', (0.75, 1), (0, 0.3), via=[(492.5, 504)], label='Withdraw', lpos=(660, 480), w=70)
    ev(d, 't5', 'wa', 'wd', (0.4, 1), (0, 0.7), via=[(412, 536)], label='Revoke template / báo Campus HR',
       lpos=(570, 542))
    foot(d, 620)
    return d


# ---------------------------------------------------------------- ST-07 Appraisal Cycle
def st07():
    d = D('ST-07 Appraisal Cycle')
    d.title(20, 8, 900, 'ST-07. Sơ đồ trạng thái Appraisal Cycle')
    names = ['Draft', 'Active', 'Mid-Year', 'Year-End', 'Normalization', 'Published', 'Closed']
    labs = ['Kích hoạt (chốt policy)', 'Tới ngày mở Mid-Year (01/06)', 'Tới 01/10', 'Tới 01/12',
            'Publish kết quả campus', 'Đóng chu kỳ']
    x, y0, gap = 200, 160, 110
    d.start('s', x + W / 2, 100, label='')
    for i, n in enumerate(names):
        st(d, f'c{i}', x, y0 + i * gap, n)
    d.end('e', x + W / 2, y0 + 7 * gap + 10, label='')
    ev(d, 't0', 's', 'c0', B, T, label='Tạo / clone', lpos=(x + W / 2 + 30, 122), w=80)
    for i, lab in enumerate(labs):
        ev(d, f't{i + 1}', f'c{i}', f'c{i + 1}', B, T, label=lab, lpos=(x + W / 2 + 12, y0 + i * gap + H + 15))
    ev(d, 't7', 'c6', 'e', B, T)
    foot(d, y0 + 7 * gap + 40)
    return d


# ---------------------------------------------------------------- ST-08 Appraisal Policy
def st08():
    d = D('ST-08 Appraisal Policy')
    d.title(20, 8, 900, 'ST-08. Sơ đồ trạng thái Appraisal Policy')
    d.start('s', 60, 200, label='')
    st(d, 'in', 240, 172, 'Inactive')
    st(d, 'ac', 660, 172, 'Active')
    d.end('e', 550, 400, label='')
    ev(d, 't1', 's', 'in', label='Tạo / clone', lpos=(92, 176), w=80)
    ev(d, 't2', 'in', 'ac', label='Bật (toggle on)', lpos=(490, 176))
    ev(d, 't3', 'ac', 'in', (0.25, 0), (0.75, 0), via=[(710, 110), (390, 110)], label='Tắt (toggle off)', lpos=(496, 84))
    ev(d, 't4', 'in', 'e', B, Lf, via=[(340, 400)], label='Xóa', lpos=(350, 330), w=40)
    ev(d, 't5', 'ac', 'e', B, R, via=[(760, 400)], label='Xóa', lpos=(770, 330), w=40)
    foot(d, 460)
    return d


# ---------------------------------------------------------------- ST-10 Normalization Record
def st10():
    d = D('ST-10 Normalization Record')
    d.title(20, 8, 1100, 'ST-10. Sơ đồ trạng thái Normalization Record (bản ghi chuẩn hóa)')
    d.start('s', 60, 200, label='')
    st(d, 'dr', 260, 172, 'Draft')
    st(d, 'ap', 640, 172, 'Applied')
    st(d, 'cf', 1020, 172, 'Confirmed')
    d.end('e', 1120, 330, label='')
    ev(d, 't1', 's', 'dr', label='Chọn mức, ghi lý do', lpos=(96, 176), w=140)
    ev(d, 't2', 'dr', 'ap', label='Tính lại điểm', lpos=(495, 176))
    ev(d, 't3', 'ap', 'dr', (0.25, 1), (0.75, 1), via=[(690, 290), (410, 290)], label='Chuẩn hóa lại', lpos=(505, 296))
    ev(d, 't4', 'ap', 'cf', label='Publish campus', lpos=(870, 176))
    ev(d, 't5', 'cf', 'e', B, T)
    foot(d, 380)
    return d


# ---------------------------------------------------------------- ST-11 User Account
def st11():
    d = D('ST-11 User Account')
    d.title(20, 8, 900, 'ST-11. Sơ đồ trạng thái User Account')
    d.start('s', 60, 200, label='')
    st(d, 'ac', 240, 172, 'Active')
    st(d, 'lk', 700, 172, 'Locked')
    ev(d, 't1', 's', 'ac', label='Tạo tài khoản', lpos=(100, 176), w=100)
    ev(d, 't2', 'ac', 'lk', label='Khóa', lpos=(530, 176), w=50)
    ev(d, 't3', 'ac', 'lk', (0.75, 0), (0.25, 0), via=[(390, 110), (750, 110)], label='HRMS: nhân viên Inactive',
       lpos=(495, 84))
    ev(d, 't4', 'lk', 'ac', (0.25, 1), (0.75, 1), via=[(750, 290), (390, 290)], label='Mở khóa', lpos=(540, 296))
    foot(d, 350)
    return d


# ---------------------------------------------------------------- ST-09 Goal Sheet
def st09():
    d = D('ST-09 Goal Sheet')
    d.title(20, 8, 1400, 'ST-09. Sơ đồ trạng thái Goal Sheet')
    comp(d, 'c1', 310, 150, 470, 470, 'Chưa đóng Mid-Year')
    comp(d, 'c2', 880, 150, 560, 140, 'Chờ L1 đánh giá Year-End')
    d.start('s', 500, 90, label='')
    st(d, 'ex', 20, 200, 'Exception', w=180)
    st(d, 'as', 350, 200, 'Assigned')
    st(d, 'gs', 350, 310, 'Goal Submitted')
    st(d, 'mys', 350, 420, 'Mid-Year Self Rated')
    st(d, 'mym', 350, 530, 'Mid-Year Manager Rated')
    st(d, 'myc', 350, 680, 'Mid-Year Completed')
    st(d, 'ysr', 910, 200, 'YE Self-Rated')
    st(d, 'ysm', 1210, 200, 'YE Self-Missing')
    st(d, 'ymr', 910, 380, 'YE Manager-Rated')
    st(d, 'ymm', 1210, 380, 'YE Manager-Missing')
    st(d, 'pre', 910, 500, 'Pre-Normalized')
    st(d, 'nor', 910, 620, 'Normalized')
    st(d, 'pub', 910, 740, 'Published')
    d.end('e', 1250, 768, label='')
    ev(d, 't0', 's', 'as', B, (0.75, 0), label='Giao mục tiêu', lpos=(512, 112), w=96)
    ev(d, 't0x', 's', 'ex', Lf, (0.5556, 0), via=[(120, 90)], label='Trùng / chưa có template', lpos=(150, 66))
    ev(d, 'tex', 'ex', 'as', (1, 0.3), (0, 0.3), label='Giao lại', lpos=(212, 194), w=64)
    ev(d, 'tdel', 'as', 'ex', (0, 0.7), (1, 0.7), label='Xóa template', lpos=(206, 244), w=92)
    ev(d, 'tsub', 'as', 'gs', B, T, label='Submit mục tiêu', lpos=(460, 268))
    ev(d, 'tra1', 'as', 'as', (1, 0.3), (0.85, 0), via=[(590, 216.8), (590, 170), (520, 170)], label='Áp lại template',
       lpos=(600, 176))
    ev(d, 'tra2', 'gs', 'as', R, (1, 0.7), via=[(630, 338), (630, 239.2)], label='Áp lại template', lpos=(640, 280))
    ev(d, 'tmys', 'gs', 'mys', B, T, label='Submit tự đánh giá Mid-Year', lpos=(460, 378))
    ev(d, 'tmym', 'mys', 'mym', B, T, label='L1 Submit Mid-Year', lpos=(460, 488))
    ev(d, 'tmyc', 'c1', 'myc', (0.2979, 1), T, label='Hết 31/07 (đóng Mid-Year)', lpos=(460, 640))
    ev(d, 'tysm', 'myc', 'ysm', (1, 0.3), T, via=[(820, 696.8), (820, 110), (1310, 110)], label='Hết hạn tự đánh giá',
       lpos=(600, 672))
    ev(d, 'tysr', 'myc', 'ysr', (1, 0.7), Lf, via=[(840, 719.2), (840, 228)], label='Submit tự đánh giá Year-End',
       lpos=(560, 724))
    ev(d, 'tymr', 'c2', 'ymr', (0.2321, 1), T, label='L1 Submit Year-End', lpos=(1020, 318))
    ev(d, 'tymm', 'c2', 'ymm', (0.7679, 1), T, label='Quá hạn tối đa của L1', lpos=(1320, 318))
    ev(d, 'tpre', 'ymr', 'pre', B, T, label='Tính điểm Year-End', lpos=(1020, 458))
    ev(d, 'tnor', 'pre', 'nor', B, T, label='Tính lại điểm', lpos=(912, 578), w=92)
    ev(d, 'tnor2', 'nor', 'nor', (1, 0.3), (0.85, 0), via=[(1150, 636.8), (1150, 590), (1080, 590)], label='Tính lại điểm',
       lpos=(1160, 596))
    ev(d, 'tpub', 'nor', 'pub', B, T, label='Publish campus', lpos=(1020, 698))
    ev(d, 'tend', 'pub', 'e')
    foot(d, 830)
    return d


ALL = [('ST-01_KPI', st01), ('ST-02_KRA', st02), ('ST-03_Template', st03), ('ST-04_Rubric', st04),
       ('ST-05_Campus_Template', st05), ('ST-06_Campus_Request', st06), ('ST-07_Appraisal_Cycle', st07),
       ('ST-08_Appraisal_Policy', st08), ('ST-09_Goal_Sheet', st09), ('ST-10_Normalization_Record', st10), ('ST-11_User_Account', st11)]

if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    for name, f in ALL:
        if len(sys.argv) > 2 and sys.argv[2] not in name:
            continue
        f().save(f'{OUT}/{name}.drawio')
