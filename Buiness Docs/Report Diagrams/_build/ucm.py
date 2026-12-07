"""Use case từng menu UC-M1 .. UC-M8 (nguồn: spec/menu.yaml, menu_access.yaml, business_rules.yaml; gốc ghi ở README).
Chạy: python ucm.py ../use-case [lọc]; phải in "0 lỗi soát"."""
import sys
from dio import D, ASSOC
from uc import incl, lab_mid, gen_route

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
W, H = 300, 84


def assoc(d, actor, ucs):
    for u in ucs:
        d.link(f'{actor}_{u}', actor, u, ASSOC)


# ---------------------------------------------------------------- UC-M1 Dashboard
def ucm1():
    d = D('UC-M1 Dashboard')
    d.title(20, 8, 1400, 'UC-M1. Use case menu 1 Dashboard')
    d.boundary('b', 250, 64, 1050, 640, 'PMS: menu 1 Dashboard')
    d.actor('chr', 120, 300, 'Corporate HR')
    d.actor('emp', 1440, 200, 'Employee')
    d.actor('cahr', 1440, 420, 'Campus HR')
    d.actor('l1', 1440, 600, 'L1 Manager')
    d.uc('u1', 760, 160, W, H, 'Đăng nhập (tài khoản Active)')
    d.uc('u2', 760, 300, W, H, 'Xem Overview theo role')
    d.uc('u3', 760, 440, W, H, 'Mở báo cáo D1 - D10')
    d.uc('u4', 560, 610, W, H, 'Lọc báo cáo theo chu kỳ, campus, department, category, L1')
    d.uc('u5', 960, 610, W, H, 'Xem danh sách nhân viên, xuất Excel')
    assoc(d, 'chr', ['u1', 'u2', 'u3'])
    assoc(d, 'emp', ['u1', 'u2', 'u3'])
    incl(d, 'x_u3', 'u3', 'u2', 'extend', (770, 352), exit=(0.5, 0), entry=(0.5, 1))
    incl(d, 'x_u4', 'u4', 'u3', 'extend', lab_mid(d, 'u4', 'u3', dy=-34))
    incl(d, 'x_u5', 'u5', 'u3', 'extend', lab_mid(d, 'u5', 'u3', dy=-34))
    gen_route(d, 'g_cahr', 'cahr', 'emp', 1540, 250)
    gen_route(d, 'g_l1', 'l1', 'emp', 1560, 218)
    return d


# ---------------------------------------------------------------- UC-M2.1 KRA - KPI Library
def ucm21():
    d = D('UC-M2.1 KRA - KPI Library')
    d.title(20, 8, 1400, 'UC-M2.1. Use case menu 2.1 KRA - KPI Library')
    d.boundary('b', 250, 64, 1050, 640, 'PMS: menu 2.1 KRA - KPI Library')
    d.actor('chr', 100, 327, 'Corporate HR')
    d.actor('cahr', 1440, 132, 'Campus HR')
    d.uc('a1', 560, 170, W, H, 'Xem KRA - KPI Library')
    d.uc('a2', 560, 300, W, H, 'Tạo / sửa KRA')
    d.uc('a3', 560, 430, W, 96, 'Tạo / sửa KPI và thuộc tính (cách đo, chiều tốt, target, Auto Rating)')
    d.uc('a4', 560, 560, W, H, 'Kích hoạt / tắt KRA, KPI')
    d.uc('a5', 1080, 495, W, 96, 'Kiểm KPI đang nằm trong template Published')
    assoc(d, 'chr', ['a1', 'a2', 'a3', 'a4'])
    assoc(d, 'cahr', ['a1'])
    incl(d, 'i_a3', 'a3', 'a5', 'include', lab_mid(d, 'a3', 'a5', dy=-30))
    incl(d, 'i_a4', 'a4', 'a5', 'include', lab_mid(d, 'a4', 'a5', dy=8))
    return d


# ---------------------------------------------------------------- UC-M2.2 Template Library
def ucm22():
    d = D('UC-M2.2 Template Library')
    d.title(20, 8, 1700, 'UC-M2.2. Use case menu 2.2 Designation Based Template Library')
    d.boundary('b', 230, 64, 1290, 900, 'PMS: menu 2.2 Template Library')
    d.actor('chr', 90, 392, 'Corporate HR')
    d.actor('cahr', 1660, 372, 'Campus HR')
    d.actor('sys', 1660, 822, 'System')
    L, M, Rc = 520, 900, 1250
    d.uc('b1', L, 160, W, 96, 'Tạo / sửa template (chức danh, Cơ sở áp dụng, KRA - KPI, trọng số)')
    d.uc('b2', M, 160, 280, H, 'Customize rubric')
    d.uc('b3', L, 290, W, H, 'Publish template')
    d.uc('b4', L, 420, W, H, 'Revoke template')
    d.uc('b5', L, 550, W, H, 'Xóa template (Draft / Revoked)')
    d.uc('b6', L, 680, W, 96, 'Duyệt / từ chối yêu cầu sửa đổi (có lý do)')
    d.uc('s1', M, 290, 280, H, 'Tự giao mục tiêu')
    d.uc('n1', M, 530, 280, 96, 'Báo Corporate HR: Có yêu cầu sửa đổi mới')
    d.uc('n2', M, 690, 280, 96, 'Báo Campus HR: Yêu cầu được duyệt / bị từ chối')
    d.uc('c1', Rc, 170, 290, H, 'Xem template của campus theo chu kỳ')
    d.uc('c2', Rc, 290, 290, H, 'Apply template cho campus')
    d.uc('c5', Rc, 410, 290, H, 'Xử lý version mới: Theo / Giữ')
    d.uc('c3', Rc, 530, 290, 96, 'Đề xuất sửa (KRA - KPI, trọng số, rubric), gửi duyệt')
    d.uc('c4', Rc, 660, 290, H, 'Withdraw yêu cầu đang chờ')
    d.uc('s3', Rc, 860, 290, 96, 'Tự từ chối yêu cầu còn chờ khi tới ngày khóa')
    assoc(d, 'chr', ['b1', 'b3', 'b4', 'b5', 'b6'])
    assoc(d, 'cahr', ['c1', 'c2', 'c5', 'c3', 'c4'])
    assoc(d, 'sys', ['s3'])
    incl(d, 'x_b2', 'b2', 'b1', 'extend', lab_mid(d, 'b2', 'b1', dy=-34))
    incl(d, 'i_c2', 'c2', 's1', 'include', lab_mid(d, 'c2', 's1', dy=-34))
    incl(d, 'i_c3', 'c3', 'n1', 'include', lab_mid(d, 'c3', 'n1', dy=-34))
    incl(d, 'i_b6', 'b6', 'n2', 'include', lab_mid(d, 'b6', 'n2', dy=-36))
    return d


# ---------------------------------------------------------------- UC-M3 Employee Goal Setting
def ucm3():
    d = D('UC-M3 Employee Goal Setting')
    d.title(20, 8, 1600, 'UC-M3. Use case menu 3 Employee Goal Setting')
    d.boundary('b', 250, 64, 1110, 880, 'PMS: menu 3 Employee Goal Setting')
    d.actor('chr', 120, 260, 'Corporate HR')
    d.actor('cahr', 1500, 260, 'Campus HR')
    d.actor('emp', 120, 700, 'Employee')
    d.actor('l1', 1500, 590, 'L1 Manager')
    d.actor('sys', 1500, 800, 'System')
    C = 805
    d.uc('h1', C, 150, 330, H, 'Xem danh sách goal sheet và kết quả giao')
    d.uc('h2', C, 260, 330, H, 'Giao lại goal sheet trùng (Manually Re-Assign Goal)')
    d.uc('h3', C, 370, 330, H, 'Gia hạn tự đánh giá Year-End (bắt buộc lý do)')
    d.uc('h4', C, 480, 330, 96, 'Comment Mid-Year; trao đổi với L1 ở Year-End')
    d.uc('e1', 520, 640, W, H, 'Xem goal sheet của mình')
    d.uc('e2', 520, 790, W, 96, 'Submit mục tiêu (Submit lại khi được điều chỉnh)')
    d.uc('e3', 905, 790, 280, H, 'Xem rubric từng KPI')
    d.uc('l1u', 1130, 640, 300, H, 'Xem goal sheet của direct report')
    d.uc('s1', 1130, 880, 300, 96, 'Nhắc nộp mục tiêu, nhắc Submit lại quá hạn')
    assoc(d, 'chr', ['h1', 'h2', 'h3', 'h4'])
    assoc(d, 'cahr', ['h1', 'h2', 'h3', 'h4'])
    assoc(d, 'emp', ['e1', 'e2'])
    assoc(d, 'l1', ['l1u'])
    assoc(d, 'sys', ['s1'])
    incl(d, 'i_e2', 'e2', 'e3', 'include', lab_mid(d, 'e2', 'e3', dy=-34))
    return d


# ---------------------------------------------------------------- UC-M4 Normalization
def ucm4():
    d = D('UC-M4 Normalization')
    d.title(20, 8, 1500, 'UC-M4. Use case menu 4 Normalization')
    d.boundary('b', 250, 64, 1000, 900, 'PMS: menu 4 Normalization')
    d.actor('chr', 90, 382, 'Corporate HR')
    d.actor('sys', 1400, 822, 'System')
    L, Rc = 540, 1040
    d.uc('n1', L, 150, W, 96, 'Xem Calibration Board (bell curve 3 đường, mức gợi ý)')
    d.uc('n8', L, 280, W, 96, 'Cấu hình cài đặt chuẩn hóa (guideline, số nhân viên tối thiểu)')
    d.uc('n2', L, 420, W, 96, 'Chọn mức cho campus hoặc từng nhân viên (bắt buộc lý do)')
    d.uc('n5', L, 560, W, 96, 'Publish kết quả của campus (popup xác nhận)')
    d.uc('n9', L, 690, W, H, 'Xem lịch sử chuẩn hóa')
    d.uc('n3', Rc, 280, 280, H, 'Xem trước Post Norm')
    d.uc('n4', Rc, 420, 280, 96, 'Tính lại điểm (Re-Calculate Rating Score)')
    d.uc('n6', Rc, 560, 280, 96, 'Lưu bản cài đặt chuẩn hóa của chu kỳ')
    d.uc('n7', Rc, 690, 280, H, 'Gửi thông báo kết quả')
    d.uc('n10', Rc, 860, 300, 96, 'Báo Corporate HR bắt đầu chuẩn hóa (01/12)')
    assoc(d, 'chr', ['n1', 'n8', 'n2', 'n5', 'n9'])
    assoc(d, 'sys', ['n10'])
    incl(d, 'x_n3', 'n3', 'n2', 'extend', lab_mid(d, 'n3', 'n2', dy=-40))
    incl(d, 'i_n2', 'n2', 'n4', 'include', lab_mid(d, 'n2', 'n4', dy=-24))
    incl(d, 'i_n6', 'n5', 'n6', 'include', lab_mid(d, 'n5', 'n6', dy=-24))
    incl(d, 'i_n7', 'n5', 'n7', 'include', lab_mid(d, 'n5', 'n7', dy=10))
    return d


# ---------------------------------------------------------------- UC-M5 Team Appraisal Review
def ucm5():
    d = D('UC-M5 Team Appraisal Review')
    d.title(20, 8, 1500, 'UC-M5. Use case menu 5 Team Appraisal Review (L1 Manager, backup)')
    d.boundary('b', 250, 64, 1010, 920, 'PMS: menu 5 Team Appraisal Review')
    d.actor('l1', 90, 412, 'L1 Manager')
    d.actor('sys', 1410, 752, 'System')
    L, Rc = 590, 1090
    d.uc('m1', L, 150, W, 96, 'Xem danh sách direct report (nhãn "Làm thay cho …")')
    d.uc('m2', L, 270, W, 96, 'Đánh giá Mid-Year từng KPI, điền Tổng kết, Submit')
    d.uc('m3', L, 390, W, 96, 'Comment, trả lời, thả cảm xúc, đính kèm file (Mid-Year)')
    d.uc('m4', L, 510, W, 96, 'Đánh giá Year-End từng KPI, nhận xét, Submit')
    d.uc('m5', L, 630, W, 96, 'Trao đổi với Campus HR / Corporate HR (Year-End, nội bộ)')
    d.uc('m8', L, 750, W, 96, 'Xem điểm L1, điểm Year-End trước chuẩn hóa của team')
    d.uc('m6', Rc, 330, 300, 110, 'Nhập Achievement (Manager), chọn mức theo rubric (có mức gợi ý), tải tài liệu')
    d.uc('m7', Rc, 560, 280, H, 'Tính điểm Year-End')
    d.uc('s1', Rc, 720, 300, 96, 'Nhắc L1 đánh giá (Mid-Year, Year-End, trễ tới hạn tối đa)')
    d.uc('s2', Rc, 860, 300, 96, 'Khóa khi quá hạn tối đa (Thiếu L1 rating)')
    assoc(d, 'l1', ['m1', 'm2', 'm3', 'm4', 'm5', 'm8'])
    assoc(d, 'sys', ['s1', 's2'])
    incl(d, 'i_m2', 'm2', 'm6', 'include', lab_mid(d, 'm2', 'm6', dy=-34))
    incl(d, 'i_m4', 'm4', 'm6', 'include', lab_mid(d, 'm4', 'm6', dy=-40))
    incl(d, 'i_m7', 'm4', 'm7', 'include', lab_mid(d, 'm4', 'm7', dy=8))
    return d


# ---------------------------------------------------------------- UC-M6 My Appraisal Rating & Review
def ucm6():
    d = D('UC-M6 My Appraisal Rating & Review')
    d.title(20, 8, 1500, 'UC-M6. Use case menu 6 My Appraisal Rating & Review')
    d.boundary('b', 250, 64, 1000, 900, 'PMS: menu 6 My Appraisal Rating & Review')
    d.actor('emp', 90, 372, 'Employee')
    d.actor('sys', 1400, 737, 'System')
    L, Rc = 540, 1040
    d.uc('p1', L, 150, W, 96, 'Tự đánh giá Mid-Year từng KPI, điền Tổng kết, Submit')
    d.uc('p2', L, 280, W, 96, 'Comment, trả lời, thả cảm xúc, đính kèm file (Mid-Year)')
    d.uc('p3', L, 410, W, 96, 'Xem đánh giá Mid-Year của L1 và bảng Kết quả Mid-Year')
    d.uc('p4', L, 540, W, 96, 'Tự đánh giá Year-End từng KPI, điền Tổng kết, Submit')
    d.uc('p5', L, 690, W, 110, 'Xem kết quả cuối sau Publish (final rating, điểm self / L1, nhận xét của L1)')
    d.uc('p6', Rc, 340, 300, 110, 'Nhập Achievement (Emp.), chọn mức theo rubric (có mức gợi ý), tải tài liệu')
    d.uc('s1', Rc, 700, 300, 96, 'Nhắc tự đánh giá (Mid-Year, Year-End)')
    d.uc('s2', Rc, 850, 300, 96, 'Khóa khi hết hạn: self = 5B (Thiếu self-rating)')
    assoc(d, 'emp', ['p1', 'p2', 'p3', 'p4', 'p5'])
    assoc(d, 'sys', ['s1', 's2'])
    incl(d, 'i_p1', 'p1', 'p6', 'include', lab_mid(d, 'p1', 'p6', dy=-40))
    incl(d, 'i_p4', 'p4', 'p6', 'include', lab_mid(d, 'p4', 'p6', dy=8))
    return d


# ---------------------------------------------------------------- UC-M7 Organization
def ucm7():
    d = D('UC-M7 Organization')
    d.title(20, 8, 1600, 'UC-M7. Use case menu 7 Organization (7.1 Org Structure, 7.2 Employee Directory)')
    d.boundary('b', 250, 64, 1050, 700, 'PMS: menu 7 Organization')
    d.actor('chr', 120, 250, 'Corporate HR')
    d.actor('hrms', 120, 560, 'HRMS')
    d.actor('emp', 1440, 160, 'Employee')
    d.actor('cahr', 1440, 380, 'Campus HR')
    d.actor('l1', 1440, 560, 'L1 Manager')
    C = 760
    d.uc('o1', C, 150, 340, 96, 'Xem Org Structure, org chart và backup resource của từng nhân viên')
    d.uc('o3', C, 290, 340, 96, 'Xem Employee Directory và hồ sơ nhân viên (theo phạm vi)')
    d.uc('o4', 620, 450, W, 96, 'Bật / tắt PMS eligible của chức danh (tab Designation)')
    d.uc('o5', 560, 640, 340, 96, 'Đồng bộ hồ sơ nhân viên (nhân viên mới, nghỉ việc, Reports To, backup)')
    assoc(d, 'chr', ['o1', 'o3', 'o4'])
    assoc(d, 'emp', ['o1', 'o3'])
    assoc(d, 'hrms', ['o5'])
    gen_route(d, 'g_cahr', 'cahr', 'emp', 1540, 212)
    gen_route(d, 'g_l1', 'l1', 'emp', 1560, 178)
    return d


# ---------------------------------------------------------------- UC-M8 Configuration
def ucm8():
    d = D('UC-M8 Configuration')
    d.title(20, 8, 1700, 'UC-M8. Use case menu 8 Configuration (8.1 Policy, 8.2 Cycle, 8.3 Access, 8.4 Notification)')
    d.boundary('b', 250, 64, 1050, 900, 'PMS: menu 8 Configuration')
    d.actor('chr', 100, 382, 'Corporate HR')
    d.actor('cahr', 1440, 322, 'Campus HR')
    d.actor('emp', 1440, 562, 'Employee')
    d.actor('sys', 1440, 767, 'System')
    d.actor('l1', 1440, 920, 'L1 Manager')
    L, C = 560, 1060
    d.uc('q1', L, 160, 290, 96, 'Tạo / sửa / clone, bật / tắt Appraisal Policy (ghi lý do)')
    d.uc('q5', L, 280, 290, 96, 'Đóng chu kỳ khi mọi campus đã Publish')
    d.uc('q7', L, 560, 290, H, 'Gán role Corporate HR và campus phụ trách')
    d.uc('q8', L, 680, 290, 96, 'Bật / tắt, sửa mẫu và lịch nhắc thông báo')
    d.uc('c1', C, 240, 320, H, 'Xem Appraisal Policy')
    d.uc('c2', C, 360, 320, 96, 'Tạo / clone, kích hoạt Appraisal Cycle')
    d.uc('c3', C, 480, 320, 96, 'Tạo / khóa / mở khóa tài khoản, gán / bỏ role Campus HR')
    d.uc('c4', C, 600, 320, H, 'Xem cấu hình thông báo')
    d.uc('s1', C, 740, 320, 96, 'Gửi thông báo theo sự kiện và lịch nhắc (23 loại)')
    d.uc('s2', C, 870, 320, 96, 'Tự khóa tài khoản khi nhân viên Inactive')
    assoc(d, 'chr', ['q1', 'q5', 'c2', 'c3', 'q7', 'q8'])
    assoc(d, 'cahr', ['c1', 'c2', 'c3'])
    assoc(d, 'emp', ['c4'])
    assoc(d, 'sys', ['s1', 's2'])
    gen_route(d, 'g_cahr', 'cahr', 'emp', 1540, 582)
    gen_route(d, 'g_l1', 'l1', 'emp', 1560, 618)
    return d



ALL = [('UC-M1_Dashboard', ucm1), ('UC-M2.1_KRA_KPI_Library', ucm21), ('UC-M2.2_Template_Library', ucm22),
       ('UC-M3_Employee_Goal_Setting', ucm3), ('UC-M4_Normalization', ucm4), ('UC-M5_Team_Appraisal_Review', ucm5),
       ('UC-M6_My_Appraisal', ucm6), ('UC-M7_Organization', ucm7), ('UC-M8_Configuration', ucm8)]

if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    for name, f in ALL:
        if len(sys.argv) > 2 and sys.argv[2] not in name:
            continue
        f().save(f'{OUT}/{name}.drawio')
