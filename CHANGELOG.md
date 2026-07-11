# CHANGELOG.md

Định dạng: `YYYY-MM-DD — Mô tả thay đổi (Giai đoạn liên quan)`.

## 2026-07-11 — Chạy EDA thật trên Kaggle, vá lỗi bootstrap

* Vá `ModuleNotFoundError: src` trên Kaggle: thêm cell bootstrap (git clone
  repo vào `/kaggle/working/`) ở đầu `00_kaggle_preflight.ipynb`,
  `02_custom_cnn.ipynb`, `03_mobilenetv2.ipynb`, `04_efficientnetb0.ipynb`.
* Đặt mặc định `KAGGLE_DATASET_SLUG = "tomatoleaf"` trong 4 notebook trên
  để `DATASET_ROOT` trỏ đúng `/kaggle/input/tomatoleaf`.
* Người dùng chạy `01_dataset_eda.ipynb` thật trên Kaggle (dataset
  `kaustubhb999/tomatoleaf`), tạo `RUN_ID=v3_1_1_20260711T063751Z`. SHA256
  và số dòng của 3 manifest khớp bit-for-bit với lần chạy canonical cũ
  (thuật toán split tái lập được, seed=42) — chỉ cần cập nhật
  `CANONICAL_RUN_ID` trong `src/data_pipeline.py` và `src/platform_config.py`
  (không cần đổi checksum/số liệu đã khoá). Cập nhật tham chiếu RUN_ID cũ
  trong notebook 02–04 và 2 notebook tạo hình slide.

## 2026-07-11 — Làm lại từ đầu (restart)

* Gộp phạm vi 2 môn Deep Learning + Computer Vision thành một đề tài
  thống nhất: "Ứng dụng Transfer Learning và so sánh các mô hình học sâu
  trong nhận diện và phân loại bệnh trên lá cà chua từ hình ảnh", dùng
  chung dataset `kaustubhb999/tomatoleaf`. Chuyển hẳn sang chạy trên
  Kaggle Notebook, bỏ Colab và local GPU.
* Commit snapshot toàn bộ trạng thái cũ trước khi dọn dẹp (`git log` —
  "Snapshot before project restart / cleanup") để có thể khôi phục nếu
  cần.
* Xóa `00_governance/` (37 file quy trình/audit), `documentation/` (23
  file hướng dẫn Colab/local, nhiều bản trùng lặp), `scripts/` (9 script
  tạo/patch notebook), `colab_artifacts/` (709 file kết quả smoke-test
  trên Colab) — không còn phù hợp với hướng chạy trên Kaggle.
* Xóa các bản notebook cũ/trùng lặp trong `notebooks/`, giữ lại bản mới
  nhất của mỗi notebook và đổi tên bỏ hậu tố phiên bản: đổi
  `00_kaggle_preflight_cv3c.ipynb` → `00_kaggle_preflight.ipynb`,
  `00_dataset_eda_v3_1_1.ipynb` → `01_dataset_eda.ipynb`,
  `01_custom_cnn_v1_3.ipynb` → `02_custom_cnn.ipynb`,
  `02_mobilenetv2_v1_3.ipynb` → `03_mobilenetv2.ipynb`,
  `03_efficientnetb0_v1_3.ipynb` → `04_efficientnetb0.ipynb`.
* Xóa file lẻ ở root không còn cần thiết: `00_dataset_eda_v2_executed.ipynb`,
  `tomato_eda_artifacts.zip`, `environment_local_notes.md`,
  `requirements_local_gpu.txt`; đổi tên `requirements_colab.txt` →
  `requirements.txt`.
* Giữ nguyên `reports/`, `exported_pdfs/`, `assets/`, và toàn bộ module
  trong `src/` (bao gồm `platform_config.py` — đã hỗ trợ sẵn đường dẫn
  Kaggle). Viết lại `README.md` và `PROJECT_STATUS.md` theo phạm vi mới.

## 2026-06-21

* Khởi tạo dự án `Tomato_Leaf_Disease_Classification/` trong
  `Deep Learning/` mà không chỉnh sửa/xóa/di chuyển bất kỳ file cũ nào.
  (Giai đoạn 0)
* Tạo bộ file quản trị: `PROJECT_PLAN.md`, `EXPERIMENT_RULES.md`,
  `DECISION_LOG.md`, `RESULT_REGISTRY.md`, `CHECKPOINTS.md` trong
  `00_governance/`. (Giai đoạn 0)
* Phát hiện skill `latex-beamer-generator` thiếu template gốc tại
  `Claude/Skill/Template/`; người dùng xác nhận dùng fallback style riêng
  cho dự án này. Ghi quyết định trong `DECISION_LOG.md`. (Giai đoạn 0)
* Tạo cấu trúc thư mục đầy đủ theo Mục 6 master prompt:
  `assets/`, `notebooks/`, `src/`, `colab_artifacts/` (và các thư mục con),
  `reports/` (`final_report/`, `final_presentation/`,
  `proposed_solution/`), `documentation/`, `exported_pdfs/`. (Giai đoạn 1)
* Tạo `README.md`, `PROJECT_STATUS.md`, `CHANGELOG.md` (file này),
  `requirements_colab.txt`, `environment_local_notes.md`. (Giai đoạn 1)
* Tạo `reports/proposed_solution/references.bib` (8 nguồn thật, xác minh
  qua WebSearch, không bịa citation). (Giai đoạn 2)
* Tạo `reports/proposed_solution/proposed_solution_report.tex` (17 mục,
  5–7 trang nội dung); compile thành công bằng `latexmk -pdf -xelatex`
  trong sandbox, ra 8 trang (1 bìa + 7 nội dung). Mục "Kết quả kỳ vọng"
  ghi rõ là kỳ vọng định tính, không phải số liệu thật, kèm banner
  "CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ." (Giai đoạn 2)
* Dùng skill `latex-beamer-generator` để tạo bộ slide Beamer:
  `preamble.tex`, `proposed_solution_slides.tex`, 6 file
  `slides/01-mo-dau.tex` … `slides/06-ket-luan.tex` (9 slide nội dung,
  fallback style theo quyết định Giai đoạn 0), cùng `.latexmkrc`. Compile
  thành công, ra 15 trang. (Giai đoạn 2)
* Tạo `presentation_script.md` (script thuyết trình đầy đủ, time-box
  từng slide, tổng ~9:50) và `anticipated_questions.md` (17 câu hỏi,
  bao phủ toàn bộ câu hỏi bắt buộc trong master prompt). (Giai đoạn 2)
* Cập nhật `reports/proposed_solution/README.md`,
  `00_governance/CHECKPOINTS.md`, `PROJECT_STATUS.md` để đánh dấu Giai
  đoạn 2 hoàn tất. (Giai đoạn 2)

## 2026-06-21 (tiếp) — Giai đoạn 2.1: Hiệu đính bộ báo cáo đề xuất (_v2)

Mọi thay đổi dưới đây tạo **phiên bản mới có hậu tố `_v2`**; KHÔNG file
gốc nào của Giai đoạn 2 (không có hậu tố `_v2`) bị ghi đè, xóa hoặc di
chuyển.

* **Fix 1 — Citation dài/lỗi trên slide:** xác định nguyên nhân gốc:
  `preamble.tex` (v1) không nạp `\usepackage{natbib}`, nên với
  `bibliographystyle{plainnat}`, `\cite{}` thường in thẳng text rút gọn
  kiểu natbib mà `.bst` ghi vào đối số optional của `\bibitem` (dạng
  `[Sandler et al.(2018)Sandler, Howard, Zhu, ...]`). Khắc phục trong
  `preamble_v2.tex` bằng 6 macro cố định, không phụ thuộc BibTeX:
  `\citeMatic`, `\citeTanLe`, `\citeKeras`, `\citePanYang`, `\citeTF`,
  `\citeSandler` — in đúng dạng ngắn yêu cầu ("Sandler et al. (2018)",
  "Tan & Le (2019)", "Pan & Yang (2010)", "TensorFlow (2024)"). Áp dụng
  trong `slides_v2/01, 03, 05`.
* **Fix 2 — Tài liệu tham khảo chiếm quá nhiều slide:** gộp về đúng 1
  slide phụ lục mới (`slides_v2/07-phu-luc-tham-khao.tex`, 2 cột,
  `\scriptsize`, 6 nguồn thực sự được trích trong slide), đặt sau
  `\appendix`. Trong lúc build và xem PDF thực tế, phát hiện `\appendix`
  của beamer gốc KHÔNG tự loại slide phụ lục khỏi
  `\inserttotalframenumber` ở footline (giả định ban đầu sai) — khắc phục
  bằng cách nạp thêm gói `appendixnumberbeamer` trong `preamble_v2.tex`,
  xác minh lại bằng build lại + đọc số trang ở footline: slide chính hiện
  đúng "n / 12", slide phụ lục hiện riêng "1 / 1".
* **Fix 3 — Khẳng định tuyệt đối ở "Đặt vấn đề":** thay "Bệnh lá là
  nguyên nhân chính làm giảm năng suất cây cà chua." bằng "Bệnh hại trên
  lá có thể làm giảm năng suất và chất lượng cây cà chua." kèm nguồn thật
  mới: Matić, S. (2021), *Agronomy*, 11(11):2188, DOI
  10.3390/agronomy11112188 — xác minh qua WebSearch + fetch trực tiếp
  trang nguồn trước khi dùng (không bịa tác giả/năm/DOI). Thêm entry
  `matic2021tomato` vào `references_v2.bib`. Áp dụng trong slide 01, báo
  cáo (mục "Đặt vấn đề"), và script thuyết trình.
* **Fix 4 — Khẳng định chắc chắn về Custom CNN:** bỏ câu khẳng định
  "Custom CNN có ít tham số nhất"; thay bằng câu có hedge: thiết kế nhỏ
  gọn, đóng vai trò baseline, số tham số thực tế sẽ được thống kê sau khi
  mô hình được xây dựng. Áp dụng trong slide 05, báo cáo (mục "Kết quả kỳ
  vọng"), script thuyết trình (Phần 5a).
* **Fix 5 — Diễn đạt sai về cách dùng tập kiểm tra:** bỏ "Tập test dùng
  đúng một lần"; thay bằng nguyên tắc chính xác: tập kiểm tra (test set)
  không được dùng để điều chỉnh kiến trúc, siêu tham số, augmentation, số
  epoch hoặc chọn checkpoint; với mỗi seed, test chỉ được đánh giá sau khi
  toàn bộ quy trình huấn luyện và checkpoint đã được cố định dựa trên tập
  huấn luyện/tập xác thực. Áp dụng đồng bộ ở 4 nơi: báo cáo (mục "Kế hoạch
  so sánh với Custom CNN và MobileNetV2"), slide 04, script thuyết trình
  (Phần 4b), và Câu 6 trong `anticipated_questions_v2.md`.
* **Fix 6 — Chuẩn hoá thuật ngữ:** thống nhất "tập huấn luyện (training
  set)", "tập xác thực (validation set)", "tập kiểm tra (test set)" trong
  báo cáo, slide, script, Q&A; sửa các chỗ dùng sai "kiểm định" theo nghĩa
  validation; KHÔNG đụng đến các chỗ dùng đúng "kiểm định thống kê"/"kiểm
  định giả thuyết" (mục "Rủi ro và hạn chế" trong báo cáo và slide 05, Câu
  14 trong Q&A vẫn dùng đúng thuật ngữ thống kê, chỉ chuẩn hoá phần
  train/validation/test xung quanh).
* **Fix 7 — Compile & kiểm tra:** biên dịch cả hai file `_v2.tex` bằng
  `latexmk -xelatex` trong `build_v2/` (báo cáo có thêm bước bibtex qua
  `references_v2.bib`); render PDF ra ảnh (`pdftoppm`) và trích văn bản
  (`pdftotext`) để xem trực tiếp toàn bộ slide và các trang báo cáo liên
  quan đến Fix 3–6. Kết quả: không còn citation dạng dài/lỗi trên slide;
  không có ký tự lỗi/hộp nullfont mới; không có bảng vượt lề; không có
  văn bản bị cắt/đè trên các trang đã xem. Một số cảnh báo cosmetic vẫn
  còn ("Missing character" ở số trang footline, "Overfull \hbox" ở vài
  đoạn văn dài) — đối chiếu với log build của v1 và xác nhận đây là cảnh
  báo đã có sẵn từ trước (cùng vị trí/độ lớn), không phải hồi quy mới do
  chỉnh sửa Giai đoạn 2.1 gây ra. File slide v2 compile ra 13 trang (12
  slide chính + 1 slide phụ lục); file báo cáo v2 compile ra 9 trang. Đã
  copy `proposed_solution_report_v2.pdf` và `proposed_solution_slides_v2.pdf`
  vào cả `reports/proposed_solution/` và `exported_pdfs/`; xác nhận file
  v1 gốc (không hậu tố) ở cả hai nơi vẫn giữ nguyên, không bị ghi đè.
* File mới tạo trong Giai đoạn 2.1 (tất cả hậu tố `_v2`, không file nào
  ghi đè file gốc): `references_v2.bib`, `preamble_v2.tex`,
  `slides_v2/01-mo-dau.tex` … `slides_v2/06-ket-luan.tex`,
  `slides_v2/07-phu-luc-tham-khao.tex` (mới hoàn toàn, không có ở v1),
  `proposed_solution_slides_v2.tex`, `proposed_solution_report_v2.tex`,
  `presentation_script_v2.md`, `anticipated_questions_v2.md`. (Giai đoạn
  2.1)

## 2026-06-22 — Bugfix `00_dataset_eda.ipynb` → `00_dataset_eda_v2.ipynb`

Người dùng chạy `notebooks/00_dataset_eda.ipynb` (v1, Giai đoạn 3A) trên
Google Colab thật và gặp 2 lỗi runtime. Phạm vi công việc: chỉ sửa hai lỗi
này, không tiếp tục Giai đoạn 3B, không huấn luyện mô hình, không tải/chạy
dataset cục bộ. Chi tiết quyết định kỹ thuật xem
`00_governance/DECISION_LOG.md` (mục 2026-06-22 — Bugfix
`00_dataset_eda_v2.ipynb`).

* Tạo `notebooks/00_dataset_eda_v2.ipynb` (sinh bằng script nội bộ
  `build_notebook_v2.py`, không hand-edit JSON). `notebooks/00_dataset_eda.ipynb`
  (v1) giữ nguyên, không bị sửa/xóa/ghi đè.
* **Sửa Lỗi 1** (`FileNotFoundError: eda_src/reproducibility.py`): thêm
  cell tạo thư mục `eda_src/` (`mkdir(parents=True, exist_ok=True)` +
  `assert`) ngay trước ba cell `%%writefile eda_src/{reproducibility,
  data_utils,visualization_utils}.py`, và cell xác minh đủ ba file ngay
  sau đó.
* **Sửa Lỗi 2** (`ValueError: Mountpoint must not already contain files`):
  thay cell `drive.mount("/content/drive")` vô điều kiện bằng logic mount
  an toàn, idempotent (helper `directory_is_empty`, `drive_is_ready`,
  `choose_clean_mountpoint`): không xóa dữ liệu, bỏ qua remount nếu đã
  mount sẵn, tự chọn mountpoint sạch khác (`/content/gdrive`, …) nếu
  `/content/drive` có file cục bộ chưa phải Drive. `PROJECT_ROOT` chỉ được
  gán và tạo thư mục SAU khi mount xác nhận thành công — không còn cell
  nào ghi vào `/content/drive` trước bước mount.
* Cell cấu hình đổi từ gán cứng `PROJECT_ROOT = Path("/content/drive/MyDrive/...")`
  sang các biến `PREFERRED_DRIVE_MOUNTPOINT`, `PROJECT_FOLDER_NAME`,
  `LOCAL_PROJECT_ROOT`; `PROJECT_ROOT` thật được resolve tại runtime sau
  mount.
* Kiểm tra local trên `00_dataset_eda_v2.ipynb` (12 mục: `nbformat.validate()`,
  cú pháp từng cell qua `ast.parse`, không output/execution_count cũ, thứ
  tự cell `eda_src` trước `%%writefile`, không tạo dir dưới `/content/drive`
  trước mount, không còn `drive.mount("/content/drive")` vô điều kiện, mọi
  cell sau mount dùng biến `PROJECT_ROOT` đã resolve, không
  `rm -rf`/`shutil.rmtree`, module nhúng khớp 100% byte-for-byte với
  `src/*.py`, không tải dataset/pretrained weight/tạo số liệu giả trong
  lúc kiểm tra local) — tất cả PASS.
* Mô phỏng 3 kịch bản chọn mountpoint bằng thư mục `/tmp` cục bộ (không
  phải Google Drive thật): (1) mountpoint ưu tiên chưa tồn tại → chọn
  đúng mountpoint ưu tiên; (2) mountpoint ưu tiên đã có `MyDrive/` → nhận
  diện đã mount, không remount; (3) mountpoint ưu tiên có file cục bộ
  nhưng không có `MyDrive/` → không xóa file, tự chuyển sang mountpoint
  khác. Cả 3 kịch bản đúng như kỳ vọng.
* Tạo `documentation/COLAB_RUN_GUIDE_v2.md` (hướng dẫn chạy
  `00_dataset_eda_v2.ipynb`, không sửa `COLAB_RUN_GUIDE.md` gốc).
* Không sửa `src/*.py`, không sửa Notebook 01–05, không sửa báo cáo/slide,
  không chạy dataset/training thật. (Bugfix Notebook 00, sau Giai đoạn 3A,
  trước Giai đoạn 3B)

## 2026-06-22 (tiếp) — Audit độc lập manifest v2 → INVALID_FOR_TRAINING, bắt đầu `00_dataset_eda_v3.ipynb`

Người dùng chạy `00_dataset_eda_v2.ipynb` thật trên Colab với dataset
Kaggle thật, tạo `tomato_eda_artifacts.zip`, tự kiểm toán độc lập và kết
luận FAIL. Claude xác nhận lại trực tiếp trên artifact thật. Chi tiết đầy
đủ: `00_governance/DECISION_LOG.md` (mục "Audit độc lập manifest v2 →
INVALID_FOR_TRAINING").

* Đánh dấu `train_manifest.csv`/`val_manifest.csv`/`test_manifest.csv`/
  `class_mapping.json`/`split_summary.json`/`split_validation_report.json`
  trong `tomato_eda_artifacts.zip` là **`INVALID_FOR_TRAINING —
  SOURCE-LINEAGE LEAKAGE`** trong `00_governance/RESULT_REGISTRY.md` và
  `PROJECT_STATUS.md`. Giữ artifact zip read-only, không xóa.
* Không sửa `00_dataset_eda.ipynb` (v1) và `00_dataset_eda_v2.ipynb`. Bắt
  đầu xây `notebooks/00_dataset_eda_v3.ipynb` (qua `build_notebook_v3.py`)
  để khắc phục 4 lỗi: source-lineage leakage (Lỗi A), near-duplicate
  connected component không đáng tin (Lỗi B), kiểm kê dataset chưa đầy đủ
  (Lỗi C), exact-duplicate vẫn tính trong evaluation (Lỗi D).
* Không tiếp tục Giai đoạn 3B trong lượt này.

## 2026-06-23 — Hoàn tất `00_dataset_eda_v3.ipynb` + `COLAB_RUN_GUIDE_v3.md`

Tiếp tục công việc khắc phục audit FAIL ngày 2026-06-22. Hoàn tất notebook
sửa lỗi và hướng dẫn chạy; KHÔNG sửa v1/v2; KHÔNG triển khai Notebook
01–05 (STOP CONDITION). Chi tiết kỹ thuật đầy đủ:
`00_governance/DECISION_LOG.md`.

* Tạo `notebooks/00_dataset_eda_v3.ipynb` (61 cell: 27 markdown + 34 code,
  sinh bằng script nội bộ `build_notebook_v3.py`, không hand-edit JSON).
  Khắc phục đồng thời 4 lỗi: source-lineage leakage (`source_group_id`
  dùng làm đơn vị split — Lỗi A), near-duplicate connected component
  không đáng tin (chuyển thành chẩn đoán cùng lớp, không transitive —
  Lỗi B), kiểm kê dataset chưa đầy đủ (duyệt toàn bộ
  `raw_dataset/tomato/`, không chỉ `train/` — Lỗi C), exact-duplicate vẫn
  tính trong evaluation (chọn representative, đánh dấu
  `selected_for_split=False` — Lỗi D).
* Kiểm tra local nhẹ (đúng phạm vi cho phép, không tải dataset Kaggle
  thật, không huấn luyện): `nbformat.validate()` PASS; `ast.parse` từng
  cell PASS; 3 module nhúng (`reproducibility.py`, `data_utils.py`,
  `visualization_utils.py`) byte-identical với `src/*.py`; thực thi
  end-to-end toàn bộ cell (trừ cell Colab-only: pip install, Kaggle auth,
  Drive mount, embed-file) trên một dataset tổng hợp (synthetic, 3 lớp ×
  21 ảnh/lớp, dựng riêng cho kiểm tra — KHÔNG phải dataset Kaggle thật)
  chạy hết không lỗi; kiểm tra đúng/sai bằng assertion trực tiếp trên
  artifact sinh ra: không `source_group_id` nào trùng giữa các split
  (xác nhận Lỗi A đã sửa), không cặp near-duplicate khác lớp nào trong
  `near_duplicate_candidates_v3.csv` (Lỗi B), không ảnh bị
  `selected_for_split=False` xuất hiện trong manifest (Lỗi D), số lớp
  trong `dataset_tree_summary.json` đúng như kỳ vọng (hỗ trợ xác nhận Lỗi
  C).
* Tạo `documentation/COLAB_RUN_GUIDE_v3.md` (không sửa
  `COLAB_RUN_GUIDE_v2.md`/`COLAB_RUN_GUIDE.md`), cập nhật danh sách
  artifact: 6 file gốc (không đổi so với v2) + 25 file trong
  `eda_artifacts/` (14 file giữ lại/đổi tên từ v2 + 13 file mới +
  `artifact_checksums.json` tính lại) = 31 file artifact tổng cộng cho
  v3 (so với 20 file ở v2).
* Không sửa `notebooks/00_dataset_eda.ipynb` (v1),
  `notebooks/00_dataset_eda_v2.ipynb`, hay `tomato_eda_artifacts.zip`
  (vẫn giữ read-only làm bằng chứng INVALID). Chưa có manifest hợp lệ mới
  cho đến khi người dùng chạy `00_dataset_eda_v3.ipynb` thật trên Colab.
  Không tiếp tục Giai đoạn 3B trong lượt này.

## 2026-06-24 — Bugfix `00_dataset_eda_v3.ipynb` → `00_dataset_eda_v3_1.ipynb`

Người dùng tự kiểm tra mã nguồn `00_dataset_eda_v3.ipynb` (không chạy trên
Colab) và phát hiện 2 lỗi triển khai thật. Đã tạo notebook sửa lỗi; KHÔNG
sửa v1/v2/v3; KHÔNG triển khai Notebook 01–05 (STOP CONDITION). Chi tiết kỹ
thuật đầy đủ: `00_governance/DECISION_LOG.md` (mục 2026-06-24).

* Tạo `notebooks/00_dataset_eda_v3_1.ipynb` (64 cell, sinh bằng patch
  nội bộ `build_notebook_v3_1.py` áp trực tiếp lên v3 qua `nbformat`,
  không hand-edit JSON). Chỉ thay đổi cell 0 (markdown mô tả), cell 11
  (logic mới), và khối cell 54–63 (10 cell mới); toàn bộ cell 1–53 còn
  lại (gồm 3 cell `%%writefile` nhúng module) giữ **byte-identical** với
  v3 — đã xác nhận bằng diff trực tiếp.
* Sửa Lỗi E (ghi artifact vào cùng thư mục `colab_artifacts/manifests`
  với v2, có nguy cơ ghi đè bằng chứng audit INVALID_FOR_TRAINING của
  v2): thêm `RUN_ID = "v3_1_<timestamp UTC>"` và đường dẫn riêng
  `colab_artifacts/eda_runs/<RUN_ID>/manifests/`, kèm `assert` đường dẫn
  khác với đường dẫn v2/v3 cũ, và cơ chế chống chạy-lại vô ý (nếu
  `run_metadata.json` của `RUN_ROOT` đã `status="completed"`, notebook
  raise `RuntimeError` thay vì âm thầm ghi đè).
* Sửa Lỗi F (`run_log.txt` được ghi TRƯỚC bước tính checksum/đóng ZIP,
  không bao giờ thật sự kết thúc bằng `STATUS=COMPLETED` phản ánh đúng
  toàn bộ pipeline đã xong): chuyển sang trình tự ghi an toàn 7 bước
  (Bước 16→18.1) — ghi nháp `run_log.txt` → tính checksum (loại trừ 3
  file không nên nằm trong tập checksum) → đóng ZIP nháp → hoàn tất
  `run_log.txt` với `STATUS=COMPLETED` → cập nhật `run_metadata.json`
  thành `status="completed"` → đóng lại ZIP cuối cùng → mở lại ZIP và
  xác minh bằng `zipfile` (`testzip() is None` + đủ toàn bộ file bắt
  buộc). Cell cuối (Bước 19) chuyển từ Markdown sang **code** đọc trực
  tiếp `run_metadata.json`/`run_log.txt`/
  `source_group_split_validation.json` từ đĩa, raise `RuntimeError` nếu
  bất kỳ điều kiện nào sai, chỉ in `"EDA V3.1 COMPLETED SUCCESSFULLY"`
  khi tất cả đã đúng.
* **Deviation tự đề xuất (ngoài yêu cầu gốc của người dùng):** mở rộng
  việc loại trừ checksum từ chỉ `run_log.txt` (theo yêu cầu Lỗi F) sang
  thêm cả `run_metadata.json` (vì nó tự thay đổi nội dung theo trạng thái
  chạy, sẽ làm sai checksum nếu tính trước khi hoàn tất) và
  `artifact_checksums.json` (file tự tham chiếu chính nó). Cấu trúc
  `artifact_checksums.json` đổi thành
  `{"schema_version": "v3_1", "excluded_files": {...lý do...}, "checksums": {...}}`.
  Ghi rõ trong `00_governance/DECISION_LOG.md` để người dùng có thể đảo
  ngược quyết định này nếu không đồng ý.
* Kiểm tra local nhẹ (đúng phạm vi cho phép, không tải dataset Kaggle
  thật, không huấn luyện): `nbformat.validate()` PASS; `ast.parse` từng
  cell PASS; không còn literal đường dẫn cứng
  `colab_artifacts/manifests` ngoài cell 11; cell cuối là `code` và chứa
  đúng chuỗi `"EDA V3.1 COMPLETED SUCCESSFULLY"`; thực thi end-to-end
  toàn bộ 64 cell (trừ cell Colab-only `!pip install`) trên một dataset
  tổng hợp mới (synthetic, 3 lớp × 19 ảnh/lớp = 57 ảnh, gồm bản gốc,
  biến thể augmentation, ảnh trùng byte-for-byte, ảnh gần-trùng cùng
  lớp, và 1 ảnh hỏng mỗi lớp) chạy hết không lỗi; assertion độc lập trên
  artifact sinh ra xác nhận: đường dẫn `MANIFEST_DIR` khác đường dẫn
  v2/v3 cũ (Lỗi E); `run_metadata.json` có `status="completed"` và
  `completed_at_utc` hợp lệ; `run_log.txt` kết thúc bằng dòng chứa
  `STATUS=COMPLETED`, xuất hiện sau các mốc tính checksum/đóng ZIP (Lỗi
  F); `artifact_checksums.json` đúng schema mới, không chứa 3 file bị
  loại trừ; ZIP mở lại được, `testzip() is None`, đủ toàn bộ file bắt
  buộc; `source_group_split_validation.json` có `status="PASS"`. Đã kiểm
  tra riêng cơ chế chống chạy-lại bằng test độc lập (giả lập
  `run_metadata.json` đã `completed`, xác nhận `RuntimeError` được raise
  đúng như thiết kế). Đã xác nhận lại SHA256 của v1/v2/v3 không đổi sau
  khi tạo v3.1.
* Tạo `documentation/COLAB_RUN_GUIDE_v3_1.md` (không sửa
  `COLAB_RUN_GUIDE_v3.md`/`_v2.md`/gốc), liệt kê 6 điểm khác biệt so với
  v3 và checklist artifact mới (32 file: 31 file trong `manifests/` +
  `run_metadata.json` nằm ngoài ZIP ở cấp `RUN_ROOT`).
* Không sửa `notebooks/00_dataset_eda.ipynb` (v1),
  `notebooks/00_dataset_eda_v2.ipynb`, `notebooks/00_dataset_eda_v3.ipynb`,
  hay `tomato_eda_artifacts.zip` (vẫn giữ read-only làm bằng chứng
  INVALID). Chưa có manifest hợp lệ mới cho đến khi người dùng chạy
  `00_dataset_eda_v3_1.ipynb` thật trên Colab. Không tiếp tục Giai đoạn
  3B trong lượt này.

## 2026-06-26 — Cursor tiếp quản handoff; kiểm toán + vá nhỏ V3.1

* Tạo `00_governance/CURSOR_HANDOFF_AUDIT.md` — kiểm toán workspace thật
  (file tồn/thiếu, SHA256 V1/V2/V3, thứ tự finalize V3 vs V3.1, xác nhận
  logic source-lineage trong code). Phát hiện `TOMATO_LEAF_PROJECT_CHAT_HANDOFF_20260623.md`
  thiếu trong workspace.
* Xác nhận `notebooks/00_dataset_eda_v3_1.ipynb` và
  `documentation/COLAB_RUN_GUIDE_v3_1.md` đã tồn tại từ 2026-06-24; SHA256
  V1/V2/V3 không đổi.
* Vá nhỏ V3.1 (không sửa V1/V2/V3): `ZIP_PATH` theo handoff spec
  (`colab_artifacts/eda_runs/tomato_eda_artifacts_{RUN_ID}.zip`), thêm
  `zip_path` vào `run_metadata.json`, `LEGACY_V2_MANIFEST_DIR` assert,
  `run_metadata.json` copy vào ZIP cuối, in `ZIP_SHA256`, kiểm tra
  `split_validation_report` và file bắt buộc trong ZIP ở cell cuối.
* Kiểm tra local synthetic PASS (`nbformat.validate`, `ast.parse`, parser,
  group-aware split, crossing detection). **Chưa chạy Colab/Kaggle thật.**
* Trạng thái: `V2 artifacts: INVALID_FOR_TRAINING`; `V3 notebook: NOT RUN
  ON REAL DATA`; `V3.1 notebook: READY_FOR_COLAB_VALIDATION`. Không tiếp tục
  Giai đoạn 3B.

## 2026-06-26 — Phase 3B.0: Canonical EDA registration + training implementation

* Canonical EDA run verified: ZIP SHA256 matches
  052f2326b6fa9d901b208296097ae4c391736dcf7a91baff5404bb7ccd3cbbbf.
  run_metadata.status=completed, split_validation_report.status=PASS,
  source_group_split_validation.status=PASS. 0 source-group crossings.
  Registered as CANONICAL_FOR_TRAINING.
* Created 00_governance/CANONICAL_EDA_RUN.md with full audit record.
* Created 00_governance/TRAINING_PROTOCOL_v1.md (preregistered — seeds,
  class weighting=NONE, augmentation, fine-tuning policy, test use).
* Created 00_governance/EVALUATION_PROTOCOL_v1.md (image-level +
  source-group-level, mean-probability aggregation).
* Created src/data_pipeline.py, src/model_builders.py,
  src/training_utils.py, src/evaluation_utils.py, src/artifact_utils.py.
* Created notebooks/01_custom_cnn.ipynb, 02_mobilenetv2.ipynb,
  03_efficientnetb0.ipynb — smoke/full modes, 3 seeds each.
* Created documentation/COLAB_TRAINING_GUIDE_v1.md.
* Local validation (2026-06-26): 18/18 PASS — static AST (5 modules + 3
  notebooks), manifest loading from real canonical manifests, source-group
  isolation (0 crossings verified), source-group aggregation with synthetic
  data, image-level metrics, artifact metadata, count rejection test,
  predictions CSV schema.
* Canonical registration updated: CANONICAL_EDA_RUN.md (exact image/SG
  counts), TRAINING_PROTOCOL_v1.md, EVALUATION_PROTOCOL_v1.md rewritten
  with real data; RESULT_REGISTRY.md, DECISION_LOG.md, PROJECT_STATUS.md
  updated.
* Status: V2 INVALID_FOR_TRAINING | V3.1.1 CANONICAL_FOR_TRAINING |
  Training results NOT_YET_AVAILABLE. READY_FOR_COLAB_GPU_SMOKE_TEST.

## 2026-06-26 — Phase 3B.1: Environment API mismatch fix

* **Root cause:** Notebooks v1 imported `capture_environment` from
  `src.training_utils` (legacy no-arg API) while calling the canonical
  three-keyword API. Colab smoke run
  `custom_cnn_smoke_seed42_20260626T144907Z` failed at environment export with
  `TypeError: unexpected keyword argument 'dataset_slug'`. Registered as
  `INCOMPLETE_SMOKE_RUN` / `FAILED_SMOKE_ENVIRONMENT_EXPORT` / `NOT_FOR_REPORTING`.
* **Fix:** `src/training_utils.py` now re-exports canonical
  `src.reproducibility.capture_environment`. Created v1_1 notebooks with early
  signature validation, timezone-aware UTC timestamps, and improved failure
  finalization.
* Created `notebooks/01_custom_cnn_v1_1.ipynb`,
  `02_mobilenetv2_v1_1.ipynb`, `03_efficientnetb0_v1_1.ipynb` (v1 notebooks
  preserved unchanged).
* Created `documentation/COLAB_TRAINING_GUIDE_v1_1.md`.
* Created `scripts/validate_phase_3b1_environment_api.py` — 26/26 PASS.
* Status: READY_TO_RERUN CUSTOM CNN SMOKE ON COLAB GPU. No scientific results yet.

## 2026-06-26 — Phase 3B.2: Smoke evaluation + two-stage config fix

* Audit bundle `phase3b_smoke_artifacts_20260626T154137Z.zip`
  (SHA256 `91a2a66bf425a3bf1e1f6cc127598d352eedf3519321de9605bd6af47e1c99c9`):
  SMOKE INTEGRITY PASS, PIPELINE PASS, FULL TRAINING CONDITIONAL.
* Registered as `TECHNICAL_SMOKE_PASS_WITH_FIXES_REQUIRED` / `NOT_FOR_REPORTING`.
* Issue A: fixed hardcoded `num_test_images=1629` in source-group metrics.
* Issue B: smoke test subset now group-aware with multi-image requirement + prob verification.
* Issue C: explicit `stage1_epochs_max` / `finetune_epochs_max` in config; smoke finetune ≤ 2.
* Created `notebooks/*_v1_2.ipynb`, `COLAB_TRAINING_GUIDE_v1_2.md`,
  `scripts/validate_phase_3b2_smoke_patch.py` (30/30 PASS).
* Status: READY_TO_RERUN THREE SHORT SMOKE TESTS. Full training NOT STARTED.

## 2026-06-26 — Phase 3B.3: Pre-full protocol and parameter accounting patch

* Audit bundle `phase3b_smoke_v1_2_artifacts_20260626T163910Z.zip`
  (SHA256 `6a6f32a7cf0f38a725c2a946df07567424523abb7af80edf0ac7542749ae958e`):
  Issues A–C PASS, SMOKE PIPELINE PASS, FULL TRAINING HOLD (Issues D–E).
* Issue D: `early_stopping_patience=10` enforced (protocol §8; v1_2 had 15).
* Issue E: stage-specific `parameter_count.json`, `model_summary_stage1.txt`,
  `model_summary_finetune.txt` for transfer models.
* Global checkpoint selection across stage 1 and fine-tune via `StageCheckpointManager`.
* Created `notebooks/*_v1_3.ipynb`, `COLAB_TRAINING_GUIDE_v1_3.md`,
  `scripts/generate_v1_3_notebooks.py`, `scripts/validate_phase_3b3_pre_full_patch.py`.
* Updated `src/training_utils.py`, `src/model_builders.py`, `src/artifact_utils.py`;
  clarified checkpoint policy in `TRAINING_PROTOCOL_v1.md` §8/§11.
* Status: READY_FOR SHORT TRANSFER SMOKE VERIFICATION. Full training NOT STARTED.

## 2026-07-10 — Phase CV-1: Computer Vision scope freeze & governance reconciliation

* Created `00_governance/CV_PROJECT_SCOPE.md` — midterm/final scope freeze, canonical
  asset registry, prohibited assets, CV-2 gate plan.
* Created `00_governance/ARTIFACT_SCHEMA_v1_3.md` — per-run directory layout;
  `ARTIFACT_SCHEMA.md` retained as historical with pointer to v1_3.
* Created `00_governance/PROTOCOL_IMPLEMENTATION_RECONCILIATION_CV1.md` — TL head
  documentation drift; NOT a scientific blocker (Option A amendment).
* Created `00_governance/SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md` — filesystem evidence audit;
  9/9 smoke runs PASS; `READY_FOR_FULL_TRAINING` (technical readiness only).
* Updated `PROJECT_STATUS.md` — Computer Vision track with granular statuses.
* Updated `RESULT_REGISTRY.md` — technical validation vs scientific results rules;
  fixed stale manifest text; smoke v1.3 registered as `TECHNICAL_VALIDATION_ONLY`.
* Updated `00_governance/DECISION_LOG.md` — CV-1 decision record.
* No full training, no architecture/hyperparameter/manifest changes.
* Status: CV-1 COMPLETE. Next phase: CV-2 (plan only, not executed).

## 2026-07-10 — Phase CV-3A: C01 Custom CNN execution preparation

* **Classification:** `EXECUTION_CONTROL_ONLY` — no scientific configuration changes.
* Added `SEEDS_TO_RUN = [42]` to `notebooks/01_custom_cnn_v1_3.ipynb` with hard validation
  `set(SEEDS_TO_RUN) ⊆ set(SEEDS)`; official campaign `SEEDS = [42, 123, 2026]` unchanged.
* Training loop iterates `SEEDS_TO_RUN` (one seed per Colab session); C01 = seed 42.
* Set `RUN_MODE = "full"` in Notebook 01 Cell 1 for intended C01 execution.
* Created `documentation/C01_CUSTOM_CNN_FULL_RUNBOOK.md`.
* Created `00_governance/C01_EXPECTED_ARTIFACT_CHECKLIST.md`.
* Created `00_governance/C01_POST_RUN_VALIDATION_PROCEDURE.md`.
* Created `00_governance/CV3A_C01_PREPARATION_REPORT.md`.
* Updated `00_governance/DECISION_LOG.md` — CV-3A execution-control decision.
* **No training executed.** No C01 artifacts fabricated. C02/C03/TL not started.
* Launch decision: `C01_READY_WITH_OPERATOR_CHECKS`.

## 2026-07-11 — Phase CV-3C: Kaggle portability, execution-control unification, preflight package

* **Classification:** `EXECUTION_CONTROL_ONLY` + `PATH_PORTABILITY_ONLY` + `PREFLIGHT_DIAGNOSTIC_ONLY` — no scientific configuration changes.
* Added `SEEDS_TO_RUN` with validation to `02_mobilenetv2_v1_3.ipynb` and `03_efficientnetb0_v1_3.ipynb`; unified semantics across NB01–03.
* Added `src/platform_config.py` and platform-aware Cells 4–5 in notebooks 01–03 (conditional Colab Drive mount; Kaggle path overrides).
* Created `src/preflight_diagnostics.py` and `notebooks/00_kaggle_preflight_cv3c.ipynb` (K0–K4; K5 optional, not auto-run).
* Created governance: `CV3C_PRE_PATCH_AUDIT.md`, `EXECUTION_CONTROL_UNIFICATION_CV3C.md`, `CV3C_NOTEBOOK_VALIDATION_REPORT.md`, `CV3C_SCIENTIFIC_INVARIANCE_AUDIT.md`, `CV3C_IMPLEMENTATION_REPORT.md`.
* Created `documentation/KAGGLE_PREFLIGHT_AND_C01_OPERATOR_RUNBOOK.md`, `TRAINING_EXECUTION_GUIDE_INDEX.md`.
* Updated `MINIMAL_REMOTE_TRAINING_PACKAGE.md`, `KAGGLE_9_RUN_CAMPAIGN_PLAN.md`, `DECISION_LOG.md`, `PROJECT_STATUS.md`.
* **No training executed.** No Kaggle K0–K4 PASS claimed without runtime evidence.
* Verdict: `CV3C_COMPLETE_WITH_PREFLIGHT_PENDING`.
