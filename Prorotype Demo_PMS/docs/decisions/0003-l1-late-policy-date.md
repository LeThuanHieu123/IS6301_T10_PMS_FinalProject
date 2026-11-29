# 0003 - L1 chấm Year-End trễ: Appraisal Policy ghi thẳng hạn chấm tối đa | 08/11/2026 | Đã chốt

**Lời gốc của BA lead (vòng v9):**
> "phần trễ hạn của L1 ở year end có thể đưa vào appraisal policy --> tối đa tới 15/12 thôi nha bro --> nếu L1 vẫn không thực hiện rating thì cái này do yếu tố con người nên hệ thống không thể cover kỹ tới đây đâu (hệ thống chỉ gửi ra các notify báo hạn và reminder thôi bro mà cái này thì configure được trong mục configuration -> notification theo cây menu đã chốt gòi)"

**Lời gốc khi duyệt các diễn giải v9.1:**
> "4. L1 chấm trễ là tự động, không cần ai gia hạn; tính theo ngày lịch --> conflict với point #5 và rule tui mentioned là gia hạn tối đa L1 chấm year end rating là tới 15/12"

**Phương án BA lead chọn** (trong 2 phương án tui đưa ra; phương án bị loại: Campus HR gia hạn từng người như BR-34):
> "Tự mở tới 15/12: Appraisal Policy ghi thẳng: L1 được chấm trễ tối đa tới hết 15/12. Từ 01/12 tới 15/12 L1 vẫn chấm và Submit được, không ai phải bấm gia hạn; hệ thống chỉ báo hạn và nhắc theo menu 8.4. Bỏ cách đếm 'ngày lịch' để khỏi hiểu lầm. Không thêm chức năng."

**Quyết định:**
- Appraisal Policy có field **hạn chấm tối đa của L1** ở Year-End, là một ngày cụ thể (`l1_late_last_date`, kiểu Date, bắt buộc). POL-2026 = 15/12/2026; POL-2025 = 15/12/2025; POL-2027 và POL-2027-C05 = 15/12/2027.
- Hạn L1 chấm của chu kỳ vẫn là 30/11. Từ 01/12 tới hết ngày tối đa, L1 (hoặc backup resource làm thay, BR-45) vẫn chấm và Submit được; không ai phải bấm gia hạn.
- Hệ thống chỉ báo hạn và nhắc theo lịch ở menu 8.4; không tự chấm thay.
- Quá hạn tối đa mà L1 chưa Submit thì khóa, goal sheet sang YE Manager-Missing, người đó không vào chuẩn hóa, không có final rating (điểm (e) đã duyệt). Pool publish khi mọi người đã có L1 rating hoặc đã qua hạn tối đa.
- Field khóa khi chu kỳ đã chốt policy sang Year-End.
- Không thêm kiểm tra năm hay chặn kích hoạt chu kỳ: reviewer chỉ ra đó là luật tự thêm.

**Tài liệu:** BR-35, BR-44, TS-30, TS-32, Data_Dictionary (Appraisal Policy, Appraisal Cycle), Data_Flow 24, 29, Status_Catalog (YE Manager-Missing), sheet Appraisal_Cycle, docx 1.5, 2, 4.9, 5.1.2, 7.1, 7.2, 8. docx / xlsx **v9.2**, build bằng `_build_scripts/patch_v9c_l1late.py`.
