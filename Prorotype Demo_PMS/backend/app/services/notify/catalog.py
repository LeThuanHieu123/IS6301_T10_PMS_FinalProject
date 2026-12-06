"""The 23 notification types of menu 8.4 (docs/design/05, Q-19 approved 10/11/2026, DR-33; v19 adds GOAL_SUBMIT_REMINDER and
REQUEST_APPROVED, decision 0022 B5, and TEMPLATE_APPLY_REMINDER, decision 0023 B2; v29 adds REQUEST_SUBMITTED and
REQUEST_REJECTED, BR-41.7, BR-41.8, decision 0037). Nothing outside this list.

Group 'event' is sent when something happens; group 'reminder' follows offset_days around a due date
(negative = before, positive = after). Recipients come from the BR of each type and are shown read-only in 8.4.
Templates use the variables listed per type, written as {tên biến}; 8.4 refuses any other variable.
"""
from dataclasses import dataclass

EMP, L1, CAHR, CHR = 'Employee', 'L1 Manager', 'Campus HR', 'Corporate HR'
SETUP, GOAL, MID, YEAR_END, NORM = 'Thiết lập và template', 'Giao mục tiêu', 'Mid-Year', 'Year-End', 'Chuẩn hóa và công bố'


@dataclass(frozen=True)
class NotificationType:
    code: str
    group: str                    # 'event' | 'reminder'
    stage: str
    title: str                    # bell title
    when: str                     # plain words for 8.4
    recipients: tuple[str, ...]
    variables: tuple[str, ...]
    template: str                 # default content
    source: str
    offsets: tuple[int, ...] = ()  # default schedule of a reminder


TYPES: tuple[NotificationType, ...] = (
    NotificationType('GOAL_ASSIGNED', 'event', GOAL, 'Đã giao mục tiêu', 'Hệ thống giao mục tiêu xong', (EMP,),
                     ('chu kỳ', 'hạn'), 'Bạn đã được giao mục tiêu của {chu kỳ}. Hạn nộp mục tiêu: {hạn}.', 'BR-32.2'),
    NotificationType('NO_TEMPLATE', 'event', GOAL, 'Nhân viên chưa có template', 'Nhân viên chưa có template khi giao mục tiêu',
                     (CHR,), ('nhân viên', 'campus', 'chu kỳ'),
                     '{nhân viên} ({campus}) chưa có template khi giao mục tiêu {chu kỳ}.', 'BR-14.2'),
    NotificationType('CYCLE_NO_POLICY', 'event', SETUP, 'Chưa có Appraisal Policy để kích hoạt chu kỳ',
                     'Campus HR kích hoạt chu kỳ nhưng chưa có policy Active cho campus + năm', (CHR,),
                     ('chu kỳ', 'campus', 'năm', 'người làm'),
                     '{người làm} không kích hoạt được {chu kỳ} của {campus}: chưa có Appraisal Policy Active '
                     'cho {campus} năm {năm}.', 'BR-35.5, TS-21.2'),
    NotificationType('GOAL_REAPPLIED', 'event', GOAL, 'Goal sheet được áp lại', 'Goal sheet được áp lại trong cửa sổ điều chỉnh',
                     (EMP, L1), ('nhân viên', 'chu kỳ', 'hạn'),
                     'Goal sheet {chu kỳ} của {nhân viên} được áp lại theo bản template mới. Hạn Submit lại: {hạn}.', 'DR-08'),
    NotificationType('REQUEST_SUBMITTED', 'event', SETUP, 'Có yêu cầu sửa đổi mới',
                     'Campus HR gửi yêu cầu sửa đổi template (Send for Approval ở menu 2.2); Corporate HR phụ trách campus, '
                     'không ai phụ trách thì mọi Corporate HR', (CHR,), ('mã yêu cầu', 'template', 'campus'),
                     'Campus {campus} gửi yêu cầu {mã yêu cầu} ({template}) chờ duyệt ở menu 2.2, tab Yêu cầu sửa đổi.',
                     'BR-41.7'),
    NotificationType('REQUEST_AUTO_REJECTED', 'event', SETUP, 'Yêu cầu bị hệ thống từ chối',
                     'Yêu cầu còn chờ duyệt tới ngày khóa điều chỉnh', (CAHR,), ('mã yêu cầu', 'template', 'ngày khóa'),
                     'Yêu cầu {mã yêu cầu} ({template}) bị hệ thống từ chối vì tới ngày khóa điều chỉnh {ngày khóa}.', 'BR-39.7'),
    NotificationType('REQUEST_APPROVED', 'event', SETUP, 'Yêu cầu được duyệt',
                     'Corporate HR duyệt yêu cầu của campus; bản đã duyệt chỉ dùng khi Campus HR bấm Apply', (CAHR,),
                     ('mã yêu cầu', 'template'),
                     'Yêu cầu {mã yêu cầu} ({template}) đã được duyệt. Bấm Apply ở menu 2.2 để dùng bản đã duyệt và giao mục tiêu.',
                     'decision 0022 B5'),
    NotificationType('REQUEST_REJECTED', 'event', SETUP, 'Yêu cầu bị từ chối', 'Corporate HR từ chối yêu cầu của campus (kèm lý do)',
                     (CAHR,), ('mã yêu cầu', 'template', 'lý do'), 'Yêu cầu {mã yêu cầu} ({template}) bị từ chối: {lý do}.',
                     'BR-41.8'),
    NotificationType('REQUEST_WITHDRAWN_BY_REVOKE', 'event', SETUP, 'Yêu cầu bị rút do revoke template',
                     'Corporate HR revoke template lúc campus đang chờ duyệt', (CAHR,), ('mã yêu cầu', 'template'),
                     'Yêu cầu {mã yêu cầu} ({template}) đã bị rút: Corporate HR đã revoke template.', 'BR-41.4'),
    NotificationType('MY_SELF_SUBMITTED', 'event', MID, 'Nhân viên đã tự đánh giá Mid-Year',
                     'Nhân viên Submit tự đánh giá Mid-Year', (L1,), ('nhân viên', 'chu kỳ'),
                     '{nhân viên} đã Submit tự đánh giá Mid-Year {chu kỳ}.', 'BR-32.5'),
    NotificationType('MY_L1_SUBMITTED', 'event', MID, 'L1 đã đánh giá Mid-Year', 'L1 Submit rating Mid-Year', (EMP,), ('chu kỳ',),
                     'L1 đã Submit rating Mid-Year {chu kỳ} của bạn.', 'BR-32.5'),
    NotificationType('MY_COMMENT_NEW', 'event', MID, 'Comment Mid-Year mới', 'Có comment Mid-Year mới trên goal sheet',
                     (EMP, L1, CAHR, CHR), ('người viết', 'nhân viên'),
                     '{người viết} vừa comment trên goal sheet Mid-Year của {nhân viên}.', 'BR-16.3'),
    NotificationType('YE_SELF_SUBMITTED', 'event', YEAR_END, 'Nhân viên đã tự đánh giá Year-End',
                     'Nhân viên Submit tự đánh giá Year-End', (L1,), ('nhân viên', 'chu kỳ'),
                     '{nhân viên} đã Submit tự đánh giá Year-End {chu kỳ}.', 'BR-32.6'),
    NotificationType('NORMALIZATION_START', 'event', NORM, 'Bắt đầu chuẩn hóa', 'Chu kỳ sang giai đoạn chuẩn hóa (01/12), một lần',
                     (CHR,), ('chu kỳ', 'campus'),
                     '{chu kỳ} của {campus} đã sang giai đoạn chuẩn hóa. Mời Corporate HR chuẩn hóa campus {campus}.',
                     'BR-32.7, DR-26'),
    NotificationType('RESULT_PUBLISHED', 'event', NORM, 'Đã công bố kết quả', 'Corporate HR publish campus', (EMP,), ('chu kỳ',),
                     'Kết quả đánh giá {chu kỳ} của bạn đã được công bố.', 'BR-32.7'),
    NotificationType('GOAL_SUBMIT_REMINDER', 'reminder', GOAL, 'Nhắc nộp mục tiêu',
                     'Tính từ hạn nộp mục tiêu của từng goal sheet (28/02, nhân viên vào giữa năm: ngày giao + số ngày Submit lại)',
                     (EMP,), ('chu kỳ', 'hạn', 'ngày đóng'),
                     'Nhắc: nộp mục tiêu {chu kỳ}, hạn {hạn}. Vẫn nộp được tới hết {ngày đóng}.', 'BR-13.2, BR-43.6, CR-021',
                     (-3, 0, 7, 14)),
    NotificationType('TEMPLATE_APPLY_REMINDER', 'reminder', GOAL, 'Nhắc Apply template',
                     'Tính từ hạn nộp mục tiêu của chu kỳ (28/02); chỉ khi còn nhân viên chưa được giao vì template chưa Apply ở campus',
                     (CAHR,), ('số người', 'campus', 'chu kỳ', 'template', 'ngày đóng'),
                     'Còn {số người} nhân viên ở {campus} chưa được giao mục tiêu {chu kỳ} vì template chưa Apply: {template}. '
                     'Bấm Apply ở menu 2.2 (tới hết {ngày đóng}).', 'BR-39.12, decision 0023 B2', (-3, 0, 7, 14)),
    NotificationType('RESUBMIT_OVERDUE', 'reminder', GOAL, 'Chưa Submit lại mục tiêu', 'Tính từ hạn Submit lại (BR-39.4)',
                     (EMP, CAHR), ('nhân viên', 'chu kỳ', 'hạn'),
                     'Goal sheet {chu kỳ} của {nhân viên} chưa Submit lại; hạn là {hạn}.', 'BR-39.8', (1, 3)),
    NotificationType('MY_SELF_REMINDER', 'reminder', MID, 'Nhắc tự đánh giá Mid-Year', 'Tính từ hạn tự đánh giá Mid-Year (20/06)',
                     (EMP,), ('chu kỳ', 'hạn', 'ngày đóng'),
                     'Nhắc: tự đánh giá Mid-Year {chu kỳ}, hạn {hạn}. Vẫn Submit được tới hết {ngày đóng}.', 'BR-43.1',
                     (-3, 0, 7, 14)),
    NotificationType('MY_L1_REMINDER', 'reminder', MID, 'Nhắc L1 đánh giá Mid-Year', 'Tính từ hạn L1 đánh giá Mid-Year (15/07)',
                     (L1,), ('chu kỳ', 'hạn', 'số người'),
                     'Nhắc: còn {số người} nhân viên chờ bạn đánh giá Mid-Year {chu kỳ}, hạn {hạn}.', 'BR-43.1', (-3, 0, 7)),
    NotificationType('YE_SELF_REMINDER', 'reminder', YEAR_END, 'Nhắc tự đánh giá Year-End',
                     'Tính từ hạn tự đánh giá Year-End (31/10, hoặc hạn đã gia hạn)', (EMP,), ('chu kỳ', 'hạn'),
                     'Nhắc: tự đánh giá Year-End {chu kỳ}, hạn {hạn}.', 'BR-34.1', (-3, 0)),
    NotificationType('YE_L1_REMINDER', 'reminder', YEAR_END, 'Nhắc L1 đánh giá Year-End', 'Tính từ hạn L1 đánh giá Year-End (30/11)',
                     (L1,), ('chu kỳ', 'hạn', 'số người'),
                     'Nhắc: còn {số người} nhân viên chờ bạn đánh giá Year-End {chu kỳ}, hạn {hạn}.', 'BR-44.1', (-3, 0)),
    NotificationType('YE_L1_LATE_REMINDER', 'reminder', YEAR_END, 'L1 đánh giá Year-End trễ hạn',
                     'Sau hạn L1 đánh giá (30/11), tới hết hạn đánh giá tối đa của Appraisal Policy (15/12)', (L1, CAHR),
                     ('chu kỳ', 'hạn', 'hạn tối đa', 'số người'),
                     'Đã quá hạn đánh giá Year-End {hạn}: còn {số người} nhân viên chưa được đánh giá. L1 đánh giá được tới hết {hạn tối đa}.',
                     'BR-44.2', (1, 7, 14)),
)

BY_CODE = {t.code: t for t in TYPES}
assert len(TYPES) == 23, 'design 05 has 23 types (DR-33, v29)'
