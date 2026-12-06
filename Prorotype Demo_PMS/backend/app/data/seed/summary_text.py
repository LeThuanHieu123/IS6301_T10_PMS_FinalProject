"""Sample text of the tab Tổng kết (BR-47.1; decision 0031 B2, CR-028; Year-End BR-47.5, CR-030): the five nhận xét tổng kết
are required for the Submit of a side, so every side the sample data submits has all five filled, never an empty one. Used
by seed L4 / L5 (Mid-Year / Year-End 2025) and the INC-6 / INC-7 scenarios (2026) for the boxes a scenario does not write
itself. Year-End reads about the whole year and its 5th box is Kế hoạch năm tới.

Plain, general sentences that fit any job (teacher, office, operations), marked as sample by the data set itself; no
numbers, so nothing invented looks like a result. The pick turns with the employee number, so two people side by side do
not read the same five lines."""

SELF = {
    'achievements': ('Hoàn thành các việc được giao trong nửa đầu năm đúng hạn.',
                     'Giữ đúng tiến độ kế hoạch của bộ phận trong học kỳ 1.',
                     'Tham gia đầy đủ các buổi sinh hoạt chuyên môn và họp bộ phận.'),
    'strengths': ('Làm việc cẩn thận, đúng quy trình của trường.',
                  'Chủ động trao đổi và phối hợp tốt với đồng nghiệp.',
                  'Giao tiếp rõ ràng với học sinh, phụ huynh và các bộ phận.'),
    'challenges': ('Khối lượng việc dồn vào cuối tháng nên có lúc trễ hạn.',
                   'Còn mất thời gian làm quen với công cụ mới của trường.',
                   'Nhiều việc phát sinh cùng lúc nên khó theo sát từng việc.'),
    'improvements': ('Cần sắp xếp thời gian tốt hơn vào cuối tháng.',
                     'Cần chủ động chia sẻ kinh nghiệm với đồng nghiệp hơn.',
                     'Cần báo cáo tiến độ sớm hơn khi gặp vướng mắc.'),
    'action_plan': ('Lập kế hoạch theo tuần cho nửa cuối năm và rà lại cùng L1 mỗi tháng.',
                    'Tham gia khóa bồi dưỡng của trường trong học kỳ 2.',
                    'Học thêm cách dùng công cụ mới và áp dụng vào việc hằng ngày.'),
}
L1 = {
    'achievements': ('Hoàn thành tốt các việc được giao trong nửa đầu năm.',
                     'Giữ đúng tiến độ công việc và báo cáo của bộ phận.',
                     'Tham gia tích cực các hoạt động chung của trường.'),
    'strengths': ('Chủ động, có trách nhiệm với công việc.',
                  'Phối hợp tốt với đồng nghiệp trong bộ phận.',
                  'Làm việc cẩn thận, ít phải làm lại.'),
    'challenges': ('Khối lượng việc cuối kỳ lớn nên áp lực về thời gian.',
                   'Cần thêm thời gian làm quen với công cụ mới.',
                   'Nhiều việc phát sinh ngoài kế hoạch trong học kỳ 1.'),
    'improvements': ('Báo cáo đúng hạn hơn vào cuối tháng.',
                     'Chủ động đề xuất cách làm mới cho bộ phận.',
                     'Chia sẻ kinh nghiệm nhiều hơn với người mới.'),
    'action_plan': ('Rà tiến độ hằng tháng cùng L1 trong nửa cuối năm.',
                    'Tham gia một khóa bồi dưỡng chuyên môn trong học kỳ 2.',
                    'Nhận thêm một việc chung của bộ phận để phát triển kỹ năng.'),
}
SELF_YE = {
    **SELF,
    'achievements': ('Hoàn thành các việc được giao trong năm đúng hạn.',
                     'Giữ đúng tiến độ kế hoạch của bộ phận trong cả năm học.',
                     'Tham gia đầy đủ các buổi sinh hoạt chuyên môn và họp bộ phận trong năm.'),
    'challenges': ('Khối lượng việc dồn vào cuối kỳ nên có lúc trễ hạn.',
                   'Còn mất thời gian làm quen với công cụ mới của trường.',
                   'Nhiều việc phát sinh cùng lúc nên khó theo sát từng việc.'),
    'action_plan': ('Lập kế hoạch theo quý cho năm tới và rà lại cùng L1 mỗi tháng.',
                    'Tham gia khóa bồi dưỡng của trường trong năm tới.',
                    'Nhận thêm một việc chung của bộ phận trong năm tới.'),
}
L1_YE = {
    **L1,
    'achievements': ('Hoàn thành tốt các việc được giao trong năm.',
                     'Giữ đúng tiến độ công việc và báo cáo của bộ phận trong cả năm.',
                     'Tham gia tích cực các hoạt động chung của trường trong năm.'),
    'challenges': ('Khối lượng việc cuối năm lớn nên áp lực về thời gian.',
                   'Cần thêm thời gian làm quen với công cụ mới.',
                   'Nhiều việc phát sinh ngoài kế hoạch trong năm.'),
    'action_plan': ('Đặt mục tiêu rõ hơn cho năm tới và rà tiến độ hằng quý cùng L1.',
                    'Tham gia một khóa bồi dưỡng chuyên môn trong năm tới.',
                    'Hướng dẫn thêm người mới của bộ phận trong năm tới.'),
}


def boxes(emp_code: str, side: str, given: dict[str, str] | None = None, phase: str = 'MY') -> dict[str, str]:
    """All five boxes of one side ('Employee' / 'L1') of a phase ('MY' / 'YE'): the text a scenario wrote itself (`given`),
    the sample for the rest."""
    n = int(emp_code.split('-')[-1])
    pool = (SELF_YE if side == 'Employee' else L1_YE) if phase == 'YE' else (SELF if side == 'Employee' else L1)
    out = {k: texts[(n + i) % len(texts)] for i, (k, texts) in enumerate(pool.items())}
    return {**out, **(given or {})}
