# feedback-doc-style

> How the user wants team docs written (bullets, readability) and diagrams produced (draw.io → image → docx)

Team-facing docs (docx định hướng) must prioritise readability: split every explanation into bullet points, never long paragraphs; plain Vietnamese with simple examples per term. Diagrams: draw with draw.io, export image, insert into the docx.

**Why:** The doc is for 3 teammates who know the business less than the user; the user reviews before sharing.
**How to apply:** Related to [project-final-assignment](../PROGRESS.md). Keep .drawio sources next to PNGs so teammates can edit.

Terminology (2026-11-08): never translate global / local configuration as "(bản) địa hóa"; use "cấu hình cấp trung ương" (global, Corporate HR) and "cấu hình cấp đơn vị" (local, campus). "Bản gốc" / "bản campus" are kept but always tied to these terms.

Font (2026-11-08): docx default font is Times New Roman (doc defaults, every style, theme major/minor fonts). Done by force_font() in _build_scripts/d_head.py; keep it for every rebuild.
