# feedback-rating-words-and-status

> PMS wording: always "đánh giá", never "chấm"; no "MY" abbreviation in labels, columns or status badges (Self Rated, Manager Rated, Mid-Year Completed); every rating status has its own colour; double-click on a row or card opens its detail

BA lead 29/11/2026 (INC-6 review, decision 0027, CR-025):
- Say **"đánh giá"** everywhere (UI, messages, notifications, prototype docs): "L1 đánh giá", "Chờ tôi đánh giá", "Người đánh giá". Never "chấm" / "chấm điểm" ("chấm công" = timekeeping stays).
- No "MY" in labels: status badges show "Self Rated", "Manager Rated", "Mid-Year Completed" (the catalog, the API and statuses.yaml keep MY Self-Rated / MY Manager-Rated / MY Completed); columns say "Tự đánh giá", "L1 đánh giá". "MY" reads like English "my" and confuses.
- Rating statuses have clearly different colours: Assigned grey, Goal Submitted blue, Self Rated amber (waits for the L1), Manager Rated violet, Mid-Year Completed green, Exception red. The Rating screen also shows the steps "Tự đánh giá → L1 đánh giá → Hoàn tất" with a tick and a date.
- Every list and every card that has a detail opens it three ways: ⋮ → Xem chi tiết, a click on the title, a double-click on the row / card (`DataTable onOpen`, `openOnDouble`).

**Why:** consistency and readability across the system; the BA lead found "MY …" and "chấm" confusing in the INC-6 demo, and wanted double-click "consistent across system".

**How to apply:** check every new label, column, badge and message against this before handing to the builder; INC-7 Year-End statuses follow the same rule. Related: [feedback-ui-list-drawer](feedback-ui-list-drawer.md), [feedback-null-dash-and-change-colour](feedback-null-dash-and-change-colour.md).
