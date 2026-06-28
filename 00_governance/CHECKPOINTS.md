# CHECKPOINTS.md — Theo dõi tiến độ theo giai đoạn

Cập nhật sau mỗi giai đoạn theo mẫu báo cáo tiến độ (Mục 22 master prompt).

---

## Giai đoạn 0 — Khảo sát Project & governance

* Trạng thái: **Hoàn tất**
* Ngày: 2026-06-21
* Đã làm: khảo sát `Deep Learning/` (không chỉnh sửa file cũ), kiểm tra
  sandbox local (Python 3.10, không có conda `ML` thật, không có
  TensorFlow), kiểm tra skill `latex-beamer-generator` (thiếu template gốc
  → người dùng chọn dùng fallback), tạo `PROJECT_PLAN.md`,
  `EXPERIMENT_RULES.md`, `DECISION_LOG.md`, `RESULT_REGISTRY.md`,
  `CHECKPOINTS.md`.
* Vấn đề còn lại: template LaTeX gốc chưa có (đã quyết định dùng fallback,
  xem [[DECISION_LOG]]).

## Giai đoạn 1 — Cấu trúc thư mục dự án

* Trạng thái: **Hoàn tất** (xem README.md, PROJECT_STATUS.md,
  CHANGELOG.md ở thư mục gốc dự án để biết chi tiết).

## Giai đoạn 2 — Bộ báo cáo đề xuất (hạn 27/06/2026)

* Trạng thái: **Hoàn tất**
* Ngày: 2026-06-21
* Đã làm: viết `proposed_solution_report.tex` (17 mục, 7 trang nội dung +
  1 trang bìa); viết `proposed_solution_slides.tex` + `preamble.tex` +
  6 file `slides/*.tex` (9 slide nội dung, theo đúng workflow skill
  `latex-beamer-generator` — đã đọc lại SOP, dùng fallback style đã quyết
  định ở Giai đoạn 0); viết `presentation_script.md` (script đầy đủ,
  time-box từng slide, tổng ~9:50); viết `anticipated_questions.md` (17
  câu hỏi, bao phủ toàn bộ các câu hỏi bắt buộc trong master prompt);
  hoàn thiện `references.bib` (8 nguồn thật, không bịa citation); tạo
  `.latexmkrc` cho thư mục `reports/proposed_solution/`.
* Kiểm tra đã chạy: biên dịch cả hai file `.tex` bằng
  `latexmk -pdf -xelatex` trong sandbox — không có lỗi LaTeX dừng biên
  dịch; report ra 8 trang (1 bìa + 7 nội dung, đúng khung 5–7 trang); slide
  ra 15 trang (bìa + 9 slide nội dung + cảm ơn + tài liệu tham khảo dạng
  allowframebreaks), chỉ có cảnh báo cosmetic "Missing character...
  nullfont" liên quan số trang footline, không ảnh hưởng nội dung tiếng
  Việt.
* Vấn đề còn lại: chưa có hình minh họa thật trong `figures/` (pipeline
  hiện trình bày bằng sơ đồ chữ, không bắt buộc cho deadline); người dùng
  nên tự biên dịch lại trên máy mình để xác nhận trước khi nộp.
* Quyết định đã ghi: không có quyết định mới ngoài fallback style đã ghi
  ở Giai đoạn 0 (xem [[DECISION_LOG]]).
* STOP CONDITION: chưa kích hoạt — không liên quan đến Giai đoạn 2 (chỉ
  kích hoạt sau khi notebook ở Giai đoạn 3 được tạo, trước khi có kết quả
  Colab thật).

## Giai đoạn 2.1 — Hiệu đính bộ báo cáo đề xuất (_v2)

* Trạng thái: **Hoàn tất**
* Ngày: 2026-06-21
* Đã làm: tạo bộ file `_v2` mới (không ghi đè file gốc Giai đoạn 2) áp
  dụng 7 fix theo yêu cầu người dùng: (1) citation ngắn cố định trên slide
  qua macro `\citeXxx` thay vì `\cite{}` thường; (2) gộp tài liệu tham
  khảo về 1 slide phụ lục sau `\appendix`, không tính vào tổng số slide
  chính; (3) bớt khẳng định tuyệt đối ở "Đặt vấn đề", thêm nguồn thật
  Matić (2021); (4) bỏ khẳng định chắc chắn "Custom CNN ít tham số nhất";
  (5) sửa nguyên tắc dùng tập kiểm tra cho chính xác (không chỉ "dùng một
  lần") — áp dụng đồng bộ ở báo cáo/slide/script/Q&A; (6) chuẩn hoá thuật
  ngữ tập huấn luyện/tập xác thực/tập kiểm tra, không đụng "kiểm định
  thống kê"; (7) compile + xem PDF trực tiếp để xác minh.
* File mới: `references_v2.bib`, `preamble_v2.tex`, `slides_v2/01–07`
  (file 07 phụ lục là mới hoàn toàn), `proposed_solution_slides_v2.tex`,
  `proposed_solution_report_v2.tex`, `presentation_script_v2.md`,
  `anticipated_questions_v2.md`.
* Lỗi phát hiện & sửa trong lúc kiểm tra: `\appendix` của beamer gốc
  không tự loại slide phụ lục khỏi `\inserttotalframenumber` — đã nạp
  thêm gói `appendixnumberbeamer`, xác minh lại bằng build + xem footline
  ("12/12" thay vì "12/13").
* Kiểm tra đã chạy: `latexmk -xelatex` cho cả hai file `_v2.tex` trong
  `build_v2/`; render PDF→PNG xem từng trang; `pdftotext` đối chiếu đúng
  văn bản Fix 3–6. Slide v2: 13 trang (12 chính + 1 phụ lục). Báo cáo v2:
  9 trang. Đã copy PDF vào `reports/proposed_solution/` và
  `exported_pdfs/`; xác nhận file v1 gốc không bị ảnh hưởng.
* Vấn đề còn lại: không có — chi tiết đầy đủ xem `CHANGELOG.md` (mục
  Giai đoạn 2.1).
* STOP CONDITION: chưa kích hoạt — không liên quan đến Giai đoạn 2.1.

## Giai đoạn 3 — 6 notebook Colab + `src/`

* Trạng thái: chưa bắt đầu.

## Giai đoạn 4 — STOP CONDITION

* Trạng thái: chưa tới. Sẽ kích hoạt sau khi Giai đoạn 3 hoàn tất.

## Giai đoạn 5 — Nhập & kiểm tra artifact thật

* Trạng thái: chưa tới. Phụ thuộc vào người dùng cung cấp kết quả Colab.

## Giai đoạn 6 — Hoàn thiện báo cáo cuối kỳ

* Trạng thái: chưa tới.
