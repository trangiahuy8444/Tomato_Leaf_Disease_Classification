# RESULT_REGISTRY.md — Đăng ký nguồn số liệu thực nghiệm thật

> **TRẠNG THÁI HIỆN TẠI: CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ
> LIỆU GIẢ.**
>
> File này chỉ được điền số liệu sau khi người dùng cung cấp artifact thật
> từ Google Colab (Giai đoạn 5) và Cursor đã kiểm tra tính đầy đủ/nhất quán
> của artifact đó.

> **`CANONICAL_FOR_TRAINING` (2026-06-26, confirmed CV-1):**
> Canonical EDA run `v3_1_1_20260626T064606Z` từ `notebooks/00_dataset_eda_v3_1_1.ipynb`.
> ZIP: `tomato_eda_artifacts_v3_1_1_20260626T064606Z.zip`
> SHA256: `052f2326b6fa9d901b208296097ae4c391736dcf7a91baff5404bb7ccd3cbbbf` (VERIFIED).
> run_metadata.status=completed; split_validation_report.status=PASS;
> source_group_split_validation.status=PASS. 10 lớp, 10 853 ảnh (147 loại trước split),
> train=7596/val=1628/test=1629, 0 source-group crossings.
> Audit độc lập: PASS WITH METHODOLOGICAL CONDITIONS — MANIFESTS VALID FOR TRAINING DESIGN.
> **Đây là manifests DUY NHẤT được phép dùng cho notebook 01–03.**
> Chi tiết: `00_governance/CANONICAL_EDA_RUN.md`.

> **`INVALID_FOR_TRAINING — SOURCE-LINEAGE LEAKAGE` (2026-06-22):**
> manifest thật từ `notebooks/00_dataset_eda_v2.ipynb`
> (`tomato_eda_artifacts.zip`, SHA256
> `90ce5be2a66908048cf0e8c677feb9116cd1ec06464aeedb8ededce59502c361`) —
> `train_manifest.csv`, `val_manifest.csv`, `test_manifest.csv`,
> `class_mapping.json`, `split_summary.json`,
> `split_validation_report.json` — **KHÔNG được dùng để huấn luyện bất kỳ
> notebook 01–05 nào.** Người dùng tự kiểm toán độc lập và Claude xác nhận
> lại trực tiếp trên artifact thật: rò rỉ "source-lineage" (biến thể
> augment của cùng ảnh nguồn nằm ở nhiều split khác nhau, SHA256 khác nên
> không bị exact-duplicate check phát hiện), cộng 3 lỗi phụ (near-duplicate
> connected component 2.475 ảnh xuyên 10 lớp không đáng tin; dataset root
> chỉ lấy `raw_dataset/tomato/train`, chưa kiểm tra toàn bộ tree; 96 group
> exact-duplicate/199 ảnh vẫn được tính trong evaluation). Chi tiết đầy đủ:
> [[DECISION_LOG]] (mục 2026-06-22 "Audit độc lập manifest v2 →
> INVALID_FOR_TRAINING"). Artifact zip và mọi bản giải nén từ nó được giữ
> read-only làm bằng chứng, không xóa. `notebooks/00_dataset_eda_v3.ipynb`
> + `documentation/COLAB_RUN_GUIDE_v3.md` đã hoàn tất và kiểm tra local
> nhẹ (2026-06-23, xem [[DECISION_LOG]]). Người dùng tự kiểm tra mã nguồn
> v3 (không chạy trên Colab) và phát hiện thêm 2 lỗi triển khai thật (Lỗi
> E: ghi artifact đè lên cùng thư mục với v2; Lỗi F: `run_log.txt` không
> phản ánh đúng trạng thái hoàn tất pipeline) — đã sửa trong
> `notebooks/00_dataset_eda_v3_1.ipynb` +
> `documentation/COLAB_RUN_GUIDE_v3_1.md`, kiểm tra local nhẹ đầy đủ
> (2026-06-24, xem [[DECISION_LOG]]). Superseded by `00_dataset_eda_v3_1_1.ipynb`.
> **(Cập nhật CV-1, 2026-07-10):** Manifest hợp lệ đã có — xem
> `CANONICAL_EDA_RUN.md` (`v3_1_1_20260626T064606Z`, `CANONICAL_FOR_TRAINING`).

> **Training results: NOT YET AVAILABLE** — no completed full-mode run registered.

> **Classification rules (CV-1, 2026-07-10):**
> * **Technical pipeline validation** — smoke runs, integrity audits, environment checks.
>   Tags: `TECHNICAL_VALIDATION_ONLY`, `NOT_FOR_REPORTING`, `NOT_SCIENTIFIC_RESULT`.
> * **Official full-mode experimental results** — `RUN_MODE="full"`, `not_for_reporting: false`,
>   registered in the scientific results table below after artifact audit.
> * Smoke metrics must **never** appear in midterm/final reports or `04_model_comparison.ipynb`.

> **`TECHNICAL_VALIDATION_ONLY` (2026-06-27, v1.3 smoke — CV-1 verified 2026-07-10):**
> Bundle: `colab_artifacts/phase3b_smoke_v1_3_artifacts_20260627T015322Z.zip`
> SHA256: `1166fe240042ca35e23142d91b2ea82aa35d42ef7f4ad08e299a91d9bcba754b`.
> Inventory: `colab_artifacts/phase3b_smoke_v1_3_inventory_20260627T015322Z.json`.
> **9/9 runs PASS** (custom_cnn × 3, mobilenetv2 × 3, efficientnetb0 × 3 seeds).
> All: `status=completed`, `run_mode=smoke`, `not_for_reporting=true`.
> **Status:** `TECHNICAL_VALIDATION_ONLY` / `NOT_FOR_REPORTING` / `NOT_SCIENTIFIC_RESULT`.
> **Pipeline gate:** `READY_FOR_FULL_TRAINING` (technical readiness only — not scientific results).
> Evidence: `00_governance/SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md`.
> **Do not register smoke metrics in the scientific results table below.**

> **`TECHNICAL_SMOKE_PASS_WITH_FIXES_REQUIRED` (2026-06-26, v1_2 bundle — superseded by v1.3):**
> Smoke artifact bundle `phase3b_smoke_v1_2_artifacts_20260626T163910Z.zip`
> SHA256: `6a6f32a7cf0f38a725c2a946df07567424523abb7af80edf0ac7542749ae958e`.
> Audit: Issues A–C PASS | SMOKE PIPELINE PASS | FULL TRAINING HOLD (Issues D–E).
> Issues D: `early_stopping_patience=15` in smoke configs vs protocol §8 (=10).
> Issue E: parameter accounting reported frozen stage-1 counts only.
> Checkpoint: fine-tune stage could overwrite better stage-1 checkpoint.
> **Status:** `TECHNICAL_SMOKE_PASS_WITH_FIXES_REQUIRED` / `NOT_FOR_REPORTING`.
> Fixed in Phase 3B.3 (`*_v1_3.ipynb`). Re-run short transfer smoke required before full training.

> **`TECHNICAL_SMOKE_PASS_WITH_FIXES_REQUIRED` (2026-06-26, v1_2 Issues A–C):**
> Smoke artifact bundle `phase3b_smoke_artifacts_20260626T154137Z.zip`
> SHA256: `91a2a66bf425a3bf1e1f6cc127598d352eedf3519321de9605bd6af47e1c99c9`.
> Audit: `SMOKE ARTIFACT INTEGRITY: PASS` | `PIPELINE EXECUTION: PASS` |
> `READINESS FOR FULL TRAINING: CONDITIONAL`.
> Issues: (A) wrong `num_test_images=1629` in source-group metrics for 50-row smoke test;
> (B) all smoke source groups had size 1 — mean aggregation untested;
> (C) transfer smoke fine-tune ran 20 epochs despite smoke budget.
> **Status:** `TECHNICAL_SMOKE_PASS_WITH_FIXES_REQUIRED` / `NOT_FOR_REPORTING`.
> Fixed in Phase 3B.2 (`*_v1_2.ipynb`). Re-run smoke required before full training.

> **`INCOMPLETE_SMOKE_RUN — ENVIRONMENT API MISMATCH` (2026-06-26):**
> Colab smoke run `custom_cnn_smoke_seed42_20260626T144907Z` (notebook v1) completed
> training and evaluation but failed exporting `environment.json`:
> `TypeError: capture_environment() got an unexpected keyword argument 'dataset_slug'`.
> **Status:** `FAILED_SMOKE_ENVIRONMENT_EXPORT` / `INCOMPLETE_SMOKE_RUN` /
> `NOT_FOR_REPORTING`. Artifact directory retained on Drive — do not delete, do not
> register metrics. Re-run with `01_custom_cnn_v1_1.ipynb` after syncing fixed `src/`.
> See `00_governance/DECISION_LOG.md` (Phase 3B.1) and
> `documentation/COLAB_TRAINING_GUIDE_v1_1.md`.

## Mục đích

Mỗi số liệu xuất hiện trong báo cáo cuối kỳ, slide cuối kỳ, hoặc notebook
`04_model_comparison.ipynb` phải truy vết được về đúng một dòng trong bảng
dưới đây, trỏ tới một file artifact cụ thể trong `colab_artifacts/`.

## Bảng đăng ký kết quả thực nghiệm chính thức (full-mode only)

> Chỉ điền sau khi `RUN_MODE="full"` hoàn tất và artifact được audit.
> Smoke runs không được đăng ký ở đây — xem mục `TECHNICAL_VALIDATION_ONLY` trên.

| Model | Seed | File nguồn | Đường dẫn | Ngày nhận | Đã kiểm tra? |
|---|---|---|---|---|---|
| Custom CNN | 42 | `seed_results.csv` | _(chưa có)_ | _(chưa có)_ | ☐ |
| Custom CNN | 123 | `seed_results.csv` | _(chưa có)_ | _(chưa có)_ | ☐ |
| Custom CNN | 2026 | `seed_results.csv` | _(chưa có)_ | _(chưa có)_ | ☐ |
| MobileNetV2 | 42 | `seed_results.csv` | _(chưa có)_ | _(chưa có)_ | ☐ |
| MobileNetV2 | 123 | `seed_results.csv` | _(chưa có)_ | _(chưa có)_ | ☐ |
| MobileNetV2 | 2026 | `seed_results.csv` | _(chưa có)_ | _(chưa có)_ | ☐ |
| EfficientNetB0 | 42 | `seed_results.csv` | _(chưa có)_ | _(chưa có)_ | ☐ |
| EfficientNetB0 | 123 | `seed_results.csv` | _(chưa có)_ | _(chưa có)_ | ☐ |
| EfficientNetB0 | 2026 | `seed_results.csv` | _(chưa có)_ | _(chưa có)_ | ☐ |

## Checklist kiểm tra trước khi đăng ký một artifact

* [ ] Đủ 3 seed (`42`, `123`, `2026`) cho mô hình này.
* [ ] `config.json` và `environment.json` có mặt và đọc được.
* [ ] `seed_results.csv` khớp với `classification_report_seed_*.csv` và
      `confusion_matrix_seed_*.csv` (cùng số lớp, cùng tên lớp).
* [ ] `training_history_seed_*.csv` không có giá trị NaN bất thường.
* [ ] `run_log.txt` không có lỗi crash giữa quá trình huấn luyện.
* [ ] Test set chỉ được dùng đúng một lần (không có dấu hiệu chọn lại theo
      test trong log).

## Nguyên tắc

* Không tự điền số liệu còn thiếu. Nếu thiếu seed hoặc thiếu file, ghi rõ
  "THIẾU" và liệt kê trong [[DECISION_LOG]] hoặc báo trực tiếp cho người
  dùng.
* Liên kết với [[EXPERIMENT_RULES]] (Mục 3 — Trung thực khoa học) và
  [[PROJECT_PLAN]] (Giai đoạn 5).
