# feedback-form-consistency

> PMS prototype create/edit forms must be consistent - every field shown as a field (disabled when not typed), dropdowns not checkboxes or native selects

In PMS create / edit forms every field of the record is an input, even when nobody types it: system-made code = disabled input with placeholder "Mã tự sinh sau khi lưu" (value when editing); computed value (Tỷ lệ L1) = disabled input; stage-locked field = disabled input + reason note. One choice = Select (long list: Combobox with search); several = MultiSelect dropdown, never a row of checkboxes, never a native `<select>`. Detail pages (not forms) still use FieldList. The same applies to filter bars and Demo tools: the user chose to drop the native select everywhere (19/11, "Đổi luôn bộ lọc"); `Pick` is built on Select.

**Why:** BA lead 19/11/2026 (CR-010): "tính consistent nó rất quan trọng -> dù nó ko phải là manual creation / edit"; reported the native select in "Tạo tài khoản" as a bug and the campus checkboxes as inconsistent.

**How to apply:** use `lib/field.ts`, `components/ds/MultiSelect.tsx`, `Combobox.tsx`, `FormField.tsx` (UI standard section 9) for every new form in INC-3+ (KRA/KPI/template codes too). Related: [feedback-prototype-code-rules](feedback-prototype-code-rules.md), [project-final-assignment](../PROGRESS.md).
