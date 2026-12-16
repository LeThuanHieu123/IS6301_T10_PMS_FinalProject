"""CR-036 custom rubrics for TPL-TCH v2 (10 customized KPIs; VB-01 keeps its seeded custom rubric).
Off levels on docs (ACA-08: 1B=99, 2B=96) and grading (KPI-02: 1B=97.5, 2B=92.5) use strictly intermediate range_from
values so BR-08.1 range checks and progress.level_for handle boundary values cleanly (no exact-level trap)."""
from app.services.template.rubric import LEVELS

Row = tuple[bool, str | None, str]


def _pack(rows: list[Row]) -> list[dict]:
    return [{'level_code': code, 'enabled': on, 'range_from': frm, 'description': desc}
            for code, (on, frm, desc) in zip(LEVELS, rows, strict=True)]


RUBRICS: dict[str, list[dict]] = {
    'obs': _pack([
        (True, '95', 'Mọi tiết dự giờ đều xếp loại Tốt; học sinh làm việc độc lập và thảo luận nhóm thực chất; bài tập có phân hóa; '
                     'tiết dạy được chọn làm tiết mẫu.'),
        (True, '90', 'Tất cả các tiết dự giờ xếp loại Tốt; mục tiêu bài học rõ ràng, nhiệm vụ học tập có phân hóa, '
                     'xử lý linh hoạt tình huống sư phạm trên lớp.'),
        (True, '86', 'Phần lớn tiết dự giờ xếp loại Tốt, không có tiết dưới Khá; thường xuyên kiểm tra mức độ hiểu bài '
                     'trong giờ và điều chỉnh kịp thời.'),
        (True, '83', 'Tất cả các tiết dự giờ đạt Khá trở lên, có ít nhất một tiết xếp loại Tốt; tiếp thu và khắc phục '
                     'rõ rệt góp ý từ lần dự giờ trước.'),
        (True, '80', 'Đạt chuẩn chuyên môn của trường; các tiết dự giờ xếp loại Khá, đủ các bước theo kế hoạch bài dạy, '
                     'quản lý lớp học tốt.'),
        (True, '77', 'Các tiết dự giờ xếp loại Khá nhưng còn lặp lại 1–2 tiêu chí yếu (phân bổ thời gian, câu hỏi chưa phân hóa).'),
        (True, '72', 'Có tiết dự giờ chỉ xếp loại Đạt; giáo viên thuyết giảng phần lớn thời gian, học sinh ít cơ hội tương tác.'),
        (True, '67', 'Nhiều tiết dự giờ chỉ xếp loại Đạt; bài dạy chưa bám sát mục tiêu; cần kế hoạch hỗ trợ và dự giờ lại.'),
        (True, '60', 'Có tiết dự giờ Chưa đạt (sai kiến thức chuyên môn hoặc mất kiểm soát lớp học); tổ chuyên môn dự giờ lại trong tháng.'),
        (True, None, 'Nhiều tiết dự giờ Chưa đạt; bắt buộc áp dụng kế hoạch hỗ trợ chuyên môn có giám sát của tổ trưởng và Ban giám hiệu.'),
    ]),
    'docs': _pack([
        (True, '100', 'Toàn bộ kế hoạch bài dạy và đề kiểm tra định kỳ nộp đúng hạn, được tổ trưởng chuyên môn duyệt ngay từ lần đầu.'),
        (False, '99', 'Tắt: với khoảng 40 hồ sơ/năm, chỉ 1 hồ sơ trễ hoặc sửa đã ở mức 97,5%.'),
        (True, '97.5', 'Tối đa 1 hồ sơ nộp trễ hoặc phải chỉnh sửa lại, có báo trước với tổ trưởng chuyên môn.'),
        (False, '96', 'Tắt: với khoảng 40 hồ sơ/năm, 2 hồ sơ trễ hoặc sửa đã về mức 95%.'),
        (True, '95', 'Có 2 hồ sơ nộp trễ hoặc chỉnh sửa, không hồ sơ nào trễ quá 2 ngày; không bao giờ lên lớp '
                     'khi chưa có kế hoạch bài dạy được duyệt.'),
        (True, '92.5', 'Có 3 hồ sơ nộp trễ hoặc phải chỉnh sửa theo góp ý của tổ trưởng chuyên môn.'),
        (True, '90', 'Có 4 hồ sơ nộp trễ hoặc phải làm lại, tổ trưởng chuyên môn phải nhắc nhở.'),
        (True, '85', 'Có 5–6 hồ sơ nộp trễ hoặc phải chỉnh sửa, gồm đề kiểm tra định kỳ phải làm lại do sai ma trận đề.'),
        (True, '80', 'Có 7–8 hồ sơ nộp trễ hoặc chưa đạt chuẩn duyệt của tổ chuyên môn.'),
        (True, None, 'Từ 9 hồ sơ trở lên nộp trễ/phải làm lại, hoặc lên lớp giảng dạy khi chưa có kế hoạch bài dạy được duyệt.'),
    ]),
    'support': _pack([
        (True, '100', 'Thực hiện đủ 100% buổi phụ đạo theo kế hoạch; ghi nhận tiến bộ từng học sinh hằng tháng trong sổ theo dõi phụ đạo '
                      'và thông tin đầy đủ tới phụ huynh.'),
        (True, '97', 'Thiếu tối đa 1 buổi có lý do chính đáng và đã tổ chức dạy bù đầy đủ.'),
        (True, '95', 'Thiếu 2 buổi theo kế hoạch, phần lớn đã được tổ chức dạy bù và ghi nhận trong sổ theo dõi phụ đạo.'),
        (True, '92', 'Thiếu 3–4 buổi phụ đạo; ghi nhận tiến bộ học sinh chưa đều hằng tháng.'),
        (True, '90', 'Đạt mức tối thiểu kế hoạch phụ đạo; duy trì sổ theo dõi phụ đạo đầy đủ, có nhận xét cuối học kỳ cho từng học sinh.'),
        (True, '85', 'Thiếu 6–7 buổi phụ đạo so với kế hoạch hỗ trợ cá nhân đã chốt.'),
        (True, '80', 'Thiếu 8–10 buổi phụ đạo; ghi chép trong sổ theo dõi phụ đạo còn sơ sài, thiếu nội dung cụ thể.'),
        (True, '70', 'Thiếu 11–15 buổi phụ đạo; có học sinh trong danh sách hầu như chưa được hỗ trợ.'),
        (True, '60', 'Thiếu 16–20 buổi phụ đạo; tổ trưởng chuyên môn phải phân công giáo viên dạy thay phụ đạo.'),
        (True, None, 'Hầu như bỏ dở kế hoạch phụ đạo hoặc không có sổ theo dõi phụ đạo.'),
    ]),
    'grading': _pack([
        (True, '100', '100% bài kiểm tra định kỳ chấm lại xác suất khớp điểm với tổ chuyên môn; lời phê cụ thể, bám sát hướng dẫn chấm.'),
        (False, '97.5', 'Tắt: với cỡ mẫu khoảng 24 bài/năm, chỉ 1 bài lệch đã về mức khoảng 95,8%.'),
        (True, '95', 'Có 1 bài lệch so với kết quả chấm lại xác suất, đã giải trình rõ ràng và điều chỉnh kịp thời.'),
        (False, '92.5', 'Tắt: với cỡ mẫu khoảng 24 bài/năm, 2 bài lệch đã về mức khoảng 91,7%.'),
        (True, '90', 'Có 2 bài lệch so với chấm lại xác suất, không có bài nào lệch quá 2 điểm trên thang 10.'),
        (True, '85', 'Có 3 bài lệch so với chấm lại xác suất; lời phê trên bài còn chung chung.'),
        (True, '80', 'Có 4 bài lệch cùng một hướng (nới tay hoặc chấm khắt khe hơn hướng dẫn chấm).'),
        (True, '75', 'Có 5–6 bài lệch; tổ chuyên môn phải tổ chức chấm lại cả đợt kiểm tra định kỳ.'),
        (True, '70', 'Có 7 bài lệch; xuất hiện bài lệch quá 2 điểm so với hướng dẫn chấm.'),
        (True, None, 'Sai lệch điểm mang tính hệ thống, có dấu hiệu nới điểm hoặc hạ điểm bất thường; chuyển Ban giám hiệu xem xét.'),
    ]),
    'COM-01': _pack([
        (True, '4.8', 'Phụ huynh gần như hài lòng tuyệt đối; khen ngợi sự quan tâm sát sao từng học sinh, không có khiếu nại.'),
        (True, '4.6', 'Phụ huynh đánh giá cao việc trao đổi thông tin kịp thời, rõ ràng và thái độ tận tâm.'),
        (True, '4.4', 'Phản hồi của phụ huynh phần lớn tích cực; giáo viên phản hồi yêu cầu đúng hạn và chu đáo.'),
        (True, '4.2', 'Cao hơn mục tiêu khảo sát; có 1–2 góp ý nhỏ mang tính xây dựng.'),
        (True, '4.2', 'Đạt đúng mục tiêu khảo sát hài lòng phụ huynh của trường (4,2 điểm / 5).'),
        (True, '4.0', 'Gần đạt mục tiêu; có phản ánh về việc phản hồi thông tin cho phụ huynh đôi lúc còn chậm.'),
        (True, '3.8', 'Nhiều góp ý về cách trao đổi và phối hợp với phụ huynh; cần lập kế hoạch cải thiện giao tiếp.'),
        (True, '3.5', 'Có khiếu nại chính thức của phụ huynh về trao đổi thông tin hoặc thái độ giao tiếp.'),
        (True, '3.2', 'Có nhiều khiếu nại từ phụ huynh; Ban giám hiệu phải trực tiếp làm việc với phụ huynh.'),
        (True, None, 'Mất niềm tin của phụ huynh lớp chủ nhiệm; ảnh hưởng nghiêm trọng tới uy tín nhà trường.'),
    ]),
    'contact': _pack([
        (True, '100', '100% học sinh trong lớp có phụ huynh trao đổi riêng hai chiều với giáo viên và được ghi nhận trên sổ liên lạc điện tử.'),
        (True, '97', 'Còn 1 học sinh chưa trao đổi được với phụ huynh, có ghi rõ lý do trên sổ liên lạc điện tử (liên hệ 3 lần chưa phản hồi).'),
        (True, '94', 'Còn 2 học sinh chưa có trao đổi riêng hai chiều với phụ huynh trong kỳ.'),
        (True, '91', 'Còn 3 học sinh chưa có trao đổi riêng hai chiều với phụ huynh.'),
        (True, '85', 'Đạt chuẩn phủ liên lạc (còn 4–5 học sinh chưa trao đổi riêng); duy trì trao đổi định kỳ trên sổ liên lạc điện tử.'),
        (True, '80', 'Còn 6–7 học sinh chưa trao đổi riêng hai chiều với phụ huynh.'),
        (True, '70', 'Còn 8–10 học sinh chưa trao đổi riêng; phần lớn mới gửi thông báo chung cả lớp.'),
        (True, '60', 'Còn 11–14 học sinh chưa có trao đổi riêng với phụ huynh.'),
        (True, '50', 'Còn 15–17 học sinh chưa có trao đổi riêng với phụ huynh.'),
        (True, None, 'Hơn một nửa lớp chưa có trao đổi riêng hai chiều với phụ huynh.'),
    ]),
    'cpd': _pack([
        (True, '150', 'Đạt từ 150% trở lên (từ 180 tiết): hoàn thành vượt lộ trình bồi dưỡng thường xuyên có chứng nhận, '
                      'vận dụng hiệu quả vào bài dạy (ghi nhận qua phiếu dự giờ) và chia sẻ chuyên đề trong tổ chuyên môn.'),
        (True, '135', 'Đạt 135% đến dưới 150% lộ trình bồi dưỡng thường xuyên; có đầy đủ chứng nhận trên LMS nội bộ và chia sẻ trong tổ.'),
        (True, '125', 'Đạt 125% đến dưới 135% lộ trình bồi dưỡng thường xuyên; hoàn thành đầy đủ chứng nhận và áp dụng tốt vào bài dạy.'),
        (True, '110', 'Đạt 110% đến dưới 125% (vượt mục tiêu bồi dưỡng thường xuyên), có đầy đủ chứng nhận trên LMS nội bộ.'),
        (True, '100', 'Đạt mục tiêu bồi dưỡng thường xuyên (120 tiết/năm) hoặc đạt mốc giữa năm (60 tiết), có chứng nhận đầy đủ.'),
        (True, '90', 'Đạt 90% đến dưới 100% lộ trình; còn thiếu một chuyên đề ngắn hạn.'),
        (True, '80', 'Đạt 80% đến dưới 90% lộ trình; thiếu hoặc bỏ dở 1–2 khóa bồi dưỡng thường xuyên.'),
        (True, '70', 'Đạt 70% đến dưới 80%; học bồi dưỡng không đều, dồn vào cuối năm.'),
        (True, '50', 'Chỉ hoàn thành khoảng một nửa lộ trình bồi dưỡng thường xuyên đăng ký.'),
        (True, None, 'Hầu như không tham gia bồi dưỡng thường xuyên trong kỳ.'),
    ]),
    'VB-02': _pack([
        (True, '5', 'Chủ động chia sẻ kế hoạch bài dạy và học liệu dùng chung, kèm cặp đồng nghiệp mới; được phụ huynh và tổ chuyên môn khen ngợi.'),
        (True, '4.75', 'Tích cực đóng góp xây dựng chuyên môn trong tổ, chủ động hỗ trợ đồng nghiệp và giao tiếp chuẩn mực với phụ huynh.'),
        (True, '4.5', 'Phối hợp nhịp nhàng với tổ chuyên môn, chủ động chia sẻ kinh nghiệm giảng dạy và lắng nghe góp ý.'),
        (True, '4', 'Phối hợp tốt trong các công việc chung của tổ và trường; trao đổi rõ ràng, tích cực.'),
        (True, '4', 'Giao tiếp chuẩn mực với đồng nghiệp và phụ huynh, tham gia đầy đủ các buổi sinh hoạt tổ chuyên môn.'),
        (True, '3.75', 'Phối hợp ở mức cơ bản; đôi khi còn thụ động khi tham gia công việc chung của tổ chuyên môn.'),
        (True, '3.5', 'Trao đổi thông tin đôi lúc chưa rõ ràng hoặc chậm phối hợp, cần tổ trưởng chuyên môn nhắc nhở.'),
        (True, '3', 'Thiếu tinh thần hợp tác trong sinh hoạt chuyên môn, gây khó khăn cho tiến độ chung của tổ.'),
        (True, '2.5', 'Thường xuyên né tránh phối hợp hoặc giao tiếp thiếu chuẩn mực với đồng nghiệp, phụ huynh.'),
        (True, None, 'Từ chối hợp tác, gây chia rẽ hoặc làm ảnh hưởng nghiêm trọng đến công việc chung của tổ và nhà trường.'),
    ]),
    'VB-03': _pack([
        (True, '5', 'Gương mẫu về đạo đức nhà giáo (Thông tư 30/2026/TT-BGDĐT Điều 6), đánh giá học sinh trung thực, khách quan '
                    'và kịp thời nhắc nhở đồng nghiệp giữ chuẩn mực.'),
        (True, '4.75', 'Luôn tôn trọng nhân cách học sinh, công bằng trong giảng dạy và đánh giá; là điểm tựa tin cậy của phụ huynh và đồng nghiệp.'),
        (True, '4.5', 'Giữ vững chuẩn mực đạo đức nhà giáo, minh bạch trong đánh giá và tôn trọng sự khác biệt của từng học sinh.'),
        (True, '4', 'Ứng xử chuẩn mực, trung thực trong chuyên môn và bảo mật thông tin học sinh, phụ huynh.'),
        (True, '4', 'Tôn trọng học sinh, trung thực trong đánh giá và báo cáo; không có vi phạm quy định đạo đức nhà giáo.'),
        (True, '3.75', 'Cơ bản tuân thủ quy định nhưng đôi lúc ứng xử thiếu kiềm chế nhẹ, đã tiếp thu ngay khi được góp ý.'),
        (True, '3.5', 'Có sơ suất trong bảo mật thông tin hoặc cách nhận xét khiến học sinh, phụ huynh băn khoăn; cần nhắc nhở.'),
        (True, '3', 'Có lời nói hoặc hành vi thiếu tôn trọng học sinh, hoặc thiếu khách quan khi đánh giá.'),
        (True, '2.5', 'Lặp lại hành vi thiếu chuẩn mực với học sinh hoặc báo cáo chuyên môn thiếu trung thực.'),
        (True, None, 'Vi phạm nghiêm trọng đạo đức nhà giáo hoặc tính trung thực trong giảng dạy, đánh giá; báo cáo Ban giám hiệu xử lý.'),
    ]),
    'VB-04': _pack([
        (True, '103.0927', 'Đúng giờ 100% số ngày làm việc trong năm: không đi trễ lần nào.'),
        (True, '102.5773', 'Đúng giờ từ 99,5% trở lên: đi trễ tối đa 1 lần trong năm.'),
        (True, '102.0618', 'Đúng giờ từ 99% đến dưới 99,5%: đi trễ 2 lần trong năm.'),
        (True, '101.0309', 'Đúng giờ từ 98% đến dưới 99%: đi trễ 3–4 lần trong năm.'),
        (True, '100', 'Đúng giờ từ 97% đến dưới 98% (đạt mục tiêu): đi trễ 5–6 lần trong năm, không bao giờ trễ tiết dạy.'),
        (True, '98.9690', 'Đúng giờ từ 96% đến dưới 97%: đi trễ 7–8 lần trong năm.'),
        (True, '96.9072', 'Đúng giờ từ 94% đến dưới 96%: đi trễ 9–12 lần trong năm.'),
        (True, '94.8453', 'Đúng giờ từ 92% đến dưới 94%: đi trễ 13–16 lần trong năm hoặc có 1 lần trễ tiết dạy.'),
        (True, '92.7835', 'Đúng giờ từ 90% đến dưới 92%: đi trễ 17–20 lần trong năm.'),
        (True, None, 'Đúng giờ dưới 90%: đi trễ hơn 20 lần trong năm.'),
    ]),
}
