"""Use case UC-00 .. UC-03 (nguồn: spec/menu_access.yaml, spec/menu.yaml, business_rules.yaml; ghi gốc ở README)."""
import sys
from dio import D, ASSOC, INCL, GEN, V

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
UCW, UCH = 330, 84


def gen_route(d, id, src, tgt, x_bus, y_in):
    """Generalization vuông góc: từ cạnh phải actor con ra x_bus, rồi vào cạnh phải actor cha ở y_in."""
    s, t = d.vs[src], d.vs[tgt]
    fy = (y_in - t.y) / t.h
    d.flow(id, src, tgt, exit=(1, 0.5), entry=(1, round(fy, 3)), via=[(x_bus, s.cy), (x_bus, y_in)],
           style='html=1;endArrow=block;endFill=0;endSize=14;strokeColor=#555555;strokeWidth=1.5;rounded=1;edgeStyle=none;')


def incl(d, id, a, b, word, lpos, exit=None, entry=None, via=()):
    """«include» / «extend»: nét đứt, mũi tên mở từ a tới b."""
    lab = f'«{word}»'
    if exit is None:
        d.link(id, a, b, INCL, label=lab, lpos=lpos, lw=70)
    else:
        d.flow(id, a, b, exit=exit, entry=entry, via=via, style=INCL + 'rounded=1;edgeStyle=none;', label=lab, lpos=lpos, lw=70,
               lcolor='#555555')


# ---------------------------------------------------------------- UC-00
def uc00():
    d = D('UC-00 Use case tổng quát')
    d.title(20, 8, 1500, 'UC-00. Use case tổng quát của PMS (theo 8 menu)')
    d.boundary('b', 270, 64, 1150, 960, 'PMS (Performance Management System)')
    d.actor('chr', 120, 420, 'Corporate HR')
    d.actor('hrms', 120, 735, 'HRMS')
    d.actor('sys', 120, 880, 'System')
    d.actor('cahr', 1580, 100, 'Campus HR')
    d.actor('emp', 1580, 430, 'Employee')
    d.actor('l1', 1580, 760, 'L1 Manager')
    B = 845
    d.uc('u2', B, 150, UCW, UCH, 'Quản lý KRA - KPI Library và Template Library (menu 2)')
    d.uc('u8a', B, 262, UCW, UCH, 'Cấu hình Appraisal Policy, Appraisal Cycle, tài khoản (menu 8.1 - 8.3)')
    d.uc('u1', B, 374, UCW, UCH, 'Xem Dashboard: Overview, báo cáo D1 - D10 (menu 1)')
    d.uc('u3', B, 486, UCW, UCH, 'Xem / quản lý goal sheet: Employee Goal Setting (menu 3)')
    d.uc('u7', B, 598, UCW, UCH, 'Xem Org Structure, Employee Directory (menu 7)')
    d.uc('u8b', B, 710, UCW, UCH, 'Xem / cấu hình Notification (menu 8.4)')
    d.uc('u4', 470, 170, 300, UCH, 'Chuẩn hóa và Publish kết quả: Normalization (menu 4)')
    d.uc('u9', 480, 773, 300, UCH, 'Đồng bộ hồ sơ nhân viên (nhân viên mới, nghỉ việc, đổi Reports To)')
    d.uc('u10', 640, 918, 420, UCH, 'Chạy system task: giao mục tiêu, tính điểm, nhắc hạn, khóa theo hạn, gửi thông báo')
    d.uc('u6', 1225, 745, 300, UCH, 'Tự đánh giá và xem kết quả: My Appraisal Rating & Review (menu 6)')
    d.uc('u5', 1225, 925, 300, UCH, 'Đánh giá direct report: Team Appraisal Review (menu 5)')
    for u in ['u4', 'u2', 'u8a', 'u1', 'u3', 'u7', 'u8b']:
        d.link(f'c_{u}', 'chr', u, ASSOC)
    for u in ['u2', 'u8a']:
        d.link(f'ca_{u}', 'cahr', u, ASSOC)
    for u in ['u1', 'u3', 'u7', 'u8b', 'u6']:
        d.link(f'e_{u}', 'emp', u, ASSOC)
    d.link('l_u5', 'l1', 'u5', ASSOC)
    d.link('h_u9', 'hrms', 'u9', ASSOC)
    d.link('s_u10', 'sys', 'u10', ASSOC)
    gen_route(d, 'g_cahr', 'cahr', 'emp', 1660, 445)
    gen_route(d, 'g_l1', 'l1', 'emp', 1660, 485)
    return d


# ---------------------------------------------------------------- UC-01
def lab_mid(d, a, b, dy=-22, w=70):
    """Hộp nhãn «...» đặt trên trung điểm đường tâm - tâm."""
    va, vb = d.vs[a], d.vs[b]
    return ((va.cx + vb.cx) / 2 - w / 2, (va.cy + vb.cy) / 2 + dy)


def uc01():
    d = D('UC-01 Thiết lập và giao mục tiêu')
    d.title(20, 8, 1500, 'UC-01. Thiết lập và giao mục tiêu (SP1 - SP4)')
    d.boundary('b', 225, 64, 1215, 970, 'PMS: thiết lập và giao mục tiêu')
    d.actor('chr', 100, 602, 'Corporate HR')
    d.actor('cahr', 1600, 470, 'Campus HR')
    d.actor('sys', 1600, 110, 'System')
    d.actor('emp', 1600, 800, 'Employee')
    W = 290
    d.uc('a1', 395, 150, W, 80, 'Tạo và kích hoạt Appraisal Policy')
    d.uc('a2', 495, 262, W, 80, 'Quản lý KRA - KPI Library')
    d.uc('a6', 560, 375, W, 80, 'Duyệt / từ chối yêu cầu sửa template của campus')
    d.uc('a3', 560, 760, W, 84, 'Tạo / sửa Designation Based Template (KRA - KPI, trọng số)')
    d.uc('a5', 600, 905, W, 80, 'Publish / Revoke template')
    d.uc('a4', 935, 870, W, 80, 'Customize rubric (range, mô tả từng mức)')
    d.uc('a7', 860, 490, W, 80, 'Tạo / clone và kích hoạt Appraisal Cycle')
    d.uc('a11', 860, 620, W, 84, 'Giao lại goal sheet ngoại lệ (Manually Re-Assign Goal)')
    d.uc('a9', 1245, 150, W, 80, 'Tự giao mục tiêu (Automatically Assign Goal)')
    d.uc('a8', 1245, 290, W, 80, 'Apply template cho campus')
    d.uc('a10', 1245, 400, W, 80, 'Đề xuất sửa template ở campus và gửi duyệt')
    d.uc('a12', 1245, 760, W, 80, 'Xem và Submit mục tiêu (Submit Goal)')
    d.uc('a13', 1245, 900, W, 80, 'Xem rubric từng KPI')
    for u in ['a1', 'a2', 'a6', 'a7', 'a11', 'a3', 'a5']:
        d.link(f'c_{u}', 'chr', u, ASSOC)
    for u in ['a8', 'a10', 'a7', 'a11']:
        d.link(f'ca_{u}', 'cahr', u, ASSOC)
    d.link('s_a9', 'sys', 'a9', ASSOC)
    d.link('e_a12', 'emp', 'a12', ASSOC)
    incl(d, 'i_a8', 'a8', 'a9', 'include', (1252, 211), exit=(0.5, 0), entry=(0.5, 1))
    incl(d, 'i_a12', 'a12', 'a13', 'include', (1252, 821), exit=(0.5, 1), entry=(0.5, 0))
    incl(d, 'x_a4', 'a4', 'a3', 'extend', lab_mid(d, 'a4', 'a3', dy=-30))
    return d


# ---------------------------------------------------------------- UC-02
def uc02():
    d = D('UC-02 Đánh giá Mid-Year và Year-End')
    d.title(20, 8, 1500, 'UC-02. Đánh giá Mid-Year và Year-End (SP5 - SP7)')
    d.boundary('b', 225, 64, 1215, 970, 'PMS: đánh giá')
    d.actor('emp', 100, 300, 'Employee')
    d.actor('l1', 1600, 300, 'L1 Manager')
    d.actor('cahr', 1600, 690, 'Campus HR')
    d.actor('sys', 100, 830, 'System')
    W = 290
    d.uc('b2', 470, 170, W, 80, 'Tự đánh giá Mid-Year')
    d.uc('b4', 470, 330, W, 80, 'Tự đánh giá Year-End')
    d.uc('b5', 470, 600, W, 80, 'Xem kết quả cuối sau khi Publish')
    d.uc('b6', 855, 250, 330, 96, 'Nhập achievement, chọn mức theo rubric (có mức gợi ý), điền Tổng kết')
    d.uc('b15', 855, 395, 330, 84, 'Tính điểm Year-End (Calculate Score pre Normalization)')
    d.uc('b3', 855, 540, 330, 84, 'Comment và trả lời trên goal sheet (Mid-Year)')
    d.uc('b8', 1240, 170, W, 80, 'Đánh giá Mid-Year của direct report')
    d.uc('b9', 1240, 330, W, 80, 'Đánh giá Year-End của direct report')
    d.uc('b10', 1240, 565, W, 84, 'Trao đổi L1 với HR ở Year-End (nội bộ)')
    d.uc('b11', 1240, 790, W, 80, 'Gia hạn tự đánh giá Year-End (bắt buộc lý do)')
    d.uc('b12', 560, 868, 520, 84, 'Khóa theo hạn: đóng Mid-Year 31/07, thiếu self-rating = 5B, L1 quá hạn tối đa')
    for u in ['b2', 'b4', 'b3', 'b5']:
        d.link(f'e_{u}', 'emp', u, ASSOC)
    for u in ['b8', 'b9', 'b3', 'b10']:
        d.link(f'l_{u}', 'l1', u, ASSOC)
    for u in ['b10', 'b11', 'b3']:
        d.link(f'ca_{u}', 'cahr', u, ASSOC)
    d.link('s_b12', 'sys', 'b12', ASSOC)
    for a, dy in [('b2', -24), ('b4', 4), ('b8', -24), ('b9', 4)]:
        incl(d, f'i_{a}', a, 'b6', 'include', lab_mid(d, a, 'b6', dy=dy))
    incl(d, 'i_b9s', 'b9', 'b15', 'include', lab_mid(d, 'b9', 'b15', dy=-30))
    return d


# ---------------------------------------------------------------- UC-03
def uc03():
    d = D('UC-03 Chuẩn hóa, công bố và dashboard')
    d.title(20, 8, 1500, 'UC-03. Chuẩn hóa, công bố kết quả và Dashboard (SP8, menu 1, menu 4)')
    d.boundary('b', 225, 64, 1215, 970, 'PMS: chuẩn hóa, công bố, dashboard')
    d.actor('chr', 100, 482, 'Corporate HR')
    d.actor('emp', 1600, 522, 'Employee')
    d.actor('l1', 1600, 722, 'L1 Manager')
    d.actor('cahr', 1600, 882, 'Campus HR')
    W = 300
    d.uc('c1', 420, 135, W, 84, 'Xem Calibration Board của campus (bell curve 3 đường)')
    d.uc('c7', 530, 255, W, 84, 'Cấu hình cài đặt chuẩn hóa (guideline, số nhân viên tối thiểu)')
    d.uc('c2', 600, 385, W, 96, 'Áp mức chuẩn hóa cho campus hoặc từng nhân viên (bắt buộc lý do)')
    d.uc('c5', 620, 540, W, 80, 'Publish kết quả của campus')
    d.uc('c8', 580, 690, W, 80, 'Đóng chu kỳ (Close)')
    d.uc('c12', 700, 862, 340, 84, 'Xem Dashboard: Overview và báo cáo D1 - D10')
    d.uc('c4', 1000, 255, W, 80, 'Xem trước Post Norm')
    d.uc('c9', 1000, 385, W, 84, 'Tính lại điểm (Re-Calculate Rating Score)')
    d.uc('c6', 1000, 520, W, 84, 'Lưu bản cài đặt chuẩn hóa của chu kỳ')
    d.uc('c10', 1000, 640, W, 80, 'Gửi thông báo kết quả')
    d.uc('c11', 1300, 560, 260, 80, 'Xem kết quả cuối (final rating)')
    for u in ['c1', 'c7', 'c2', 'c5', 'c8', 'c12']:
        d.link(f'c_{u}', 'chr', u, ASSOC)
    d.link('e_c11', 'emp', 'c11', ASSOC)
    for a in ['emp', 'l1', 'cahr']:
        d.link(f'{a}_c12', a, 'c12', ASSOC)
    incl(d, 'x_c4', 'c4', 'c2', 'extend', lab_mid(d, 'c4', 'c2', dy=-26))
    incl(d, 'i_c2', 'c2', 'c9', 'include', lab_mid(d, 'c2', 'c9', dy=-24))
    incl(d, 'i_c6', 'c5', 'c6', 'include', lab_mid(d, 'c5', 'c6', dy=-26))
    incl(d, 'i_c10', 'c5', 'c10', 'include', lab_mid(d, 'c5', 'c10', dy=4))
    return d


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    for name, f in [('UC-00_Tong_quat', uc00), ('UC-01_Thiet_lap_giao_muc_tieu', uc01), ('UC-02_Danh_gia', uc02),
                    ('UC-03_Chuan_hoa_cong_bo_dashboard', uc03)]:
        if len(sys.argv) > 2 and sys.argv[2] not in name:
            continue
        f().save(f'{OUT}/{name}.drawio')
