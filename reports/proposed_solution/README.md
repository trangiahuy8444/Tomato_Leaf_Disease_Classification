# reports/proposed_solution/README.md

Bộ tài liệu cho buổi báo cáo đề xuất giải pháp, **Thứ Bảy, 27/06/2026**.

Tên chính thức: "Đề xuất giải pháp nhận diện bệnh lá cà chua sử dụng
EfficientNetB0 kết hợp tăng cường dữ liệu, học chuyển giao và tinh chỉnh
mô hình".

## File trong thư mục này

| File | Nội dung | Trạng thái |
|---|---|---|
| `proposed_solution_report.tex` / `.pdf` | Báo cáo viết, 17 mục, 7 trang nội dung + 1 trang bìa | ✅ Hoàn thành, đã compile (Giai đoạn 2, 2026-06-21) |
| `proposed_solution_slides.tex` / `.pdf` | Slide Beamer, 9 slide nội dung + bìa/cảm ơn/tài liệu tham khảo, ~9:50 | ✅ Hoàn thành, đã compile (Giai đoạn 2, 2026-06-21) |
| `preamble.tex` | Package/màu/theme dùng chung cho slide (fallback style) | ✅ Hoàn thành |
| `.latexmkrc` | Cấu hình biên dịch XeLaTeX, output vào `build/` | ✅ Hoàn thành |
| `slides/01-mo-dau.tex` … `slides/06-ket-luan.tex` | 6 file slide theo nhóm nội dung (skill latex-beamer-generator) | ✅ Hoàn thành |
| `presentation_script.md` | Kịch bản thuyết trình đầy đủ, có time-box từng slide | ✅ Hoàn thành |
| `anticipated_questions.md` | 17 câu hỏi dự kiến kèm trả lời (≥15 yêu cầu) | ✅ Hoàn thành |
| `references.bib` | Trích dẫn BibTeX dùng chung cho report + slide (8 nguồn thật) | ✅ Hoàn thành |
| `figures/` | Hình minh họa pipeline/kiến trúc | Chưa có hình (pipeline hiện trình bày bằng sơ đồ chữ trong `.tex`); có thể bổ sung hình vẽ thật ở giai đoạn sau, không bắt buộc cho deadline 27/06 |

**Đã biên dịch và kiểm tra trong sandbox của Claude:** cả
`proposed_solution_report.tex` và `proposed_solution_slides.tex` đã được
biên dịch thử bằng `latexmk -pdf -xelatex` (xem log trong `build/`),
không có lỗi LaTeX gây dừng biên dịch (chỉ có vài cảnh báo
"Missing character...nullfont" liên quan đến số trang trong footline,
không ảnh hưởng nội dung tiếng Việt). Người dùng nên tự biên dịch lại
trên máy mình (hoặc Overleaf) để xác nhận trước khi nộp, vì sandbox của
Claude không phải môi trường LaTeX chính thức của người dùng.

## Lưu ý quan trọng

Đây là **báo cáo đề xuất**, được hoàn thành **trước khi có kết quả thực
nghiệm thật**. Mọi số liệu "kết quả kỳ vọng" trong các file này phải được
ghi rõ là kỳ vọng/giả định kế hoạch, không phải kết quả đo được. Không có
accuracy/F1 thật nào trong các file này.

## Giai đoạn 2.1 — Bản hiệu đính `_v2` (2026-06-21)

Sau khi rà soát, người dùng yêu cầu 7 chỉnh sửa trên bộ tài liệu Giai đoạn
2. Theo nguyên tắc "không ghi đè file hiện tại", toàn bộ kết quả hiệu
đính nằm trong các file mới có hậu tố `_v2`; các file v1 ở trên giữ
nguyên 100% và vẫn là bản đã nộp/duyệt ở Giai đoạn 2.

| File `_v2` | Nội dung | Trạng thái |
|---|---|---|
| `proposed_solution_report_v2.tex` / `.pdf` | Báo cáo đã hiệu đính (Fix 3,4,5,6), 9 trang | ✅ Hoàn thành, đã compile |
| `proposed_solution_slides_v2.tex` / `.pdf` | Slide đã hiệu đính (Fix 1,2,4,5,6), 13 trang (12 chính + 1 phụ lục) | ✅ Hoàn thành, đã compile |
| `preamble_v2.tex` | Thêm `natbib`, `appendixnumberbeamer`, macro `\citeXxx` cố định | ✅ Hoàn thành |
| `slides_v2/01-mo-dau.tex` … `slides_v2/06-ket-luan.tex` | Slide chính đã hiệu đính | ✅ Hoàn thành |
| `slides_v2/07-phu-luc-tham-khao.tex` | Slide phụ lục tài liệu tham khảo (mới, sau `\appendix`) | ✅ Hoàn thành |
| `presentation_script_v2.md` | Script đã hiệu đính (Fix 3,4,5,6) | ✅ Hoàn thành |
| `anticipated_questions_v2.md` | Q&A đã hiệu đính (Câu 6 chính, Câu 7/14 chuẩn hoá thuật ngữ) | ✅ Hoàn thành |
| `references_v2.bib` | Thêm nguồn `matic2021tomato` (9 nguồn thật) | ✅ Hoàn thành |

7 fix đã áp dụng: (1) citation ngắn cố định trên slide; (2) tài liệu tham
khảo gộp về 1 slide phụ lục, không tính vào tổng slide chính; (3) bớt
khẳng định tuyệt đối ở "Đặt vấn đề" + nguồn thật; (4) bỏ khẳng định chắc
chắn về Custom CNN; (5) sửa nguyên tắc dùng tập kiểm tra cho chính xác;
(6) chuẩn hoá thuật ngữ train/validation/test; (7) compile + kiểm tra
trực quan. Chi tiết đầy đủ: xem `CHANGELOG.md` (mục Giai đoạn 2.1) và
`00_governance/CHECKPOINTS.md`.

Trong lúc kiểm tra (Fix 7), phát hiện và sửa một lỗi: `\appendix` của
beamer gốc không tự loại slide phụ lục khỏi tổng số slide hiển thị ở
footline — đã khắc phục bằng gói `appendixnumberbeamer`.

## Ghi chú về style LaTeX/Beamer

Skill `latex-beamer-generator` yêu cầu một template SOP gốc
(`BEAMER_SOP.md`, `colors.tex`, `math-macros.tex`) chưa có sẵn trên máy
người dùng. Theo quyết định ngày 2026-06-21 (xem
`00_governance/DECISION_LOG.md`), các file `.tex` trong thư mục này dùng
một bộ style **fallback** tự thiết kế, biên dịch bằng `xelatex`/`latexmk`,
hỗ trợ tiếng Việt qua `fontspec` + `polyglossia`. Có thể thay thế khi
người dùng cung cấp template thật.
