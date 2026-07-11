# PROJECT_STATUS.md

> Cập nhật lần cuối: 2026-07-11

---

## Computer Vision Track (Phase CV-3C — 2026-07-11)

| Status key | Value | Evidence |
|---|---|---|
| `CANONICAL_EDA_READY` | ✅ **READY** | run `v3_1_1_20260626T064606Z` |
| `CUSTOM_CNN_SMOKE_STATUS` | ✅ **PASS** (v1.3) | 3/3 seeds 2026-06-27 |
| `TRANSFER_SMOKE_STATUS` | ✅ **PASS** (v1.3) | MobileNetV2 + EfficientNetB0 3/3 seeds |
| `PIPELINE_TECHNICAL_READINESS` | ✅ **READY_FOR_FULL_TRAINING** | Smoke v1.3 verified |
| `PLATFORM_PORTABILITY` | ✅ **PATCHED** (CV-3C) | `platform_config.py`; NB01–03 Kaggle/Colab paths |
| `EXECUTION_CONTROL` | ✅ **UNIFIED** (CV-3C) | `SEEDS_TO_RUN` on NB01–03 |
| `KAGGLE_PREFLIGHT` | ⏳ **IMPLEMENTED_NOT_EXECUTED** | `00_kaggle_preflight_cv3c.ipynb` — K0–K4 pending operator |
| `CUSTOM_CNN_FULL_STATUS` | ⏳ **NOT_STARTED** | No `*_full_*` run directories |
| `TRANSFER_FULL_STATUS` | ⏳ **NOT_STARTED** | No TL full-mode runs |

**Scientific results:** `CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ.`

**CV-3C verdict:** `CV3C_COMPLETE_WITH_PREFLIGHT_PENDING`

**Next operator action:** Run Kaggle preflight K0–K4; return `kaggle_preflight_report.json` for review. Do not start C01 until reviewed.

---

## Computer Vision Track (Phase CV-1 — 2026-07-10)

Scope freeze: `00_governance/CV_PROJECT_SCOPE.md`

| Status key | Value | Evidence |
|---|---|---|
| `CANONICAL_EDA_READY` | ✅ **READY** | `CANONICAL_EDA_RUN.md` — run `v3_1_1_20260626T064606Z`, `CANONICAL_FOR_TRAINING` |
| `CUSTOM_CNN_SMOKE_STATUS` | ✅ **PASS** (v1.3) | 3/3 seeds completed 2026-06-27; `SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md` |
| `TRANSFER_SMOKE_STATUS` | ✅ **PASS** (v1.3) | MobileNetV2 3/3 + EfficientNetB0 3/3 seeds 2026-06-27; same audit |
| `PIPELINE_TECHNICAL_READINESS` | ✅ **READY_FOR_FULL_TRAINING** | Smoke v1.3 bundle verified on disk 2026-07-10 |
| `CUSTOM_CNN_FULL_STATUS` | ⏳ **NOT_STARTED** | No `*_full_*` run directories |
| `TRANSFER_FULL_STATUS` | ⏳ **NOT_STARTED** | No TL full-mode runs |
| `MIDTERM_ANALYSIS_STATUS` | ⏳ **NOT_STARTED** | Requires Custom CNN full artifacts |
| `FINAL_COMPARISON_STATUS` | ⏳ **NOT_STARTED** | Requires all full runs + `04_model_comparison.ipynb` |

**Scientific results:** `CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ.`

Smoke v1.3 = technical validation only (`NOT_FOR_REPORTING`). Not scientific results.

**Next phase:** CV-2 — Custom CNN Pre-Full Readiness Gate (plan in `CV_PROJECT_SCOPE.md` §6).

---

## Trạng thái tổng quan (Deep Learning — historical)

| Giai đoạn | Trạng thái |
|---|---|
| 0 — Khảo sát & governance | ✅ Hoàn tất |
| 1 — Cấu trúc thư mục | ✅ Hoàn tất |
| 2 — Báo cáo đề xuất (hạn 27/06/2026) | ✅ Hoàn tất (2026-06-21) — đã compile, xem `reports/proposed_solution/README.md` |
| 2.1 — Hiệu đính bộ báo cáo đề xuất (_v2) | ✅ Hoàn tất (2026-06-21) — 7 fix, file `_v2`, v1 giữ nguyên |
| 3A — Notebook 00 EDA | ✅ v2 hoàn tất bugfix runtime (2026-06-21/22); ❌ manifest v2 **INVALID_FOR_TRAINING** (audit 2026-06-22); ✅ `00_dataset_eda_v3.ipynb` + `COLAB_RUN_GUIDE_v3.md` hoàn tất (2026-06-23); ✅ `00_dataset_eda_v3_1.ipynb` + `COLAB_RUN_GUIDE_v3_1.md` + kiểm toán Cursor (2026-06-26, chưa chạy Colab) — xem dưới |
| 3B — Notebook 01–03 + shared modules (huấn luyện) | ✅ v1_3 smoke PASS (2026-06-27) — **READY_FOR_FULL_TRAINING** (technical); see CV Track above |
| 4 — STOP CONDITION (chờ Colab smoke + full run) | ⏳ Chưa tới |
| 5 — Nhập & kiểm tra artifact thật | ⏳ Chưa tới |
| 6 — Báo cáo cuối kỳ 15–20 trang | ⏳ Chưa tới |

## Bugfix Notebook 00 (2026-06-22)

Người dùng đã chạy `notebooks/00_dataset_eda.ipynb` (v1) trên Colab thật và
gặp 2 lỗi runtime (thiếu thư mục `eda_src/` trước `%%writefile`; mount
Drive vô điều kiện gây lỗi khi `/content/drive` đã có file). Đã tạo
`notebooks/00_dataset_eda_v2.ipynb` sửa cả hai lỗi, kiểm tra local đầy đủ
(12 mục + mô phỏng 3 kịch bản mountpoint), không sửa v1, không sửa `src/`,
không chạy dataset/training thật. Chi tiết: `CHANGELOG.md` (2026-06-22),
`00_governance/DECISION_LOG.md` (2026-06-22), hướng dẫn chạy:
`documentation/COLAB_RUN_GUIDE_v2.md`.

## Audit độc lập & INVALID_FOR_TRAINING (2026-06-22)

Người dùng đã chạy `00_dataset_eda_v2.ipynb` thật trên Colab (dataset
Kaggle thật `kaustubhb999/tomatoleaf`), tạo `tomato_eda_artifacts.zip`,
rồi tự kiểm toán độc lập artifact này và kết luận
**`FAIL — KHÔNG ĐƯỢC DÙNG CÁC MANIFEST HIỆN TẠI ĐỂ HUẤN LUYỆN.`** Claude
xác nhận lại trực tiếp trên artifact thật (không chỉ tin lời): 4 lỗi đều
đúng — source-lineage leakage (biến thể augment cùng nguồn nằm ở nhiều
split), near-duplicate connected component không đáng tin (2.475 ảnh
xuyên 10 lớp), dataset root chưa kiểm tra toàn bộ tree
(`raw_dataset/tomato/train` only), và exact-duplicate vẫn tính trong
evaluation. Chi tiết: `00_governance/DECISION_LOG.md` (2026-06-22, mục
"Audit độc lập manifest v2"), `00_governance/RESULT_REGISTRY.md`.

**TRẠNG THÁI MANIFEST v2: `INVALID_FOR_TRAINING — SOURCE-LINEAGE
LEAKAGE`.** Không dùng `train/val/test_manifest.csv` từ
`tomato_eda_artifacts.zip` cho Notebook 01–05. `notebooks/00_dataset_eda.ipynb`
(v1) và `notebooks/00_dataset_eda_v2.ipynb` giữ nguyên, không sửa; đang
xây `notebooks/00_dataset_eda_v3.ipynb` để khắc phục.

## Hoàn tất `00_dataset_eda_v3.ipynb` + `COLAB_RUN_GUIDE_v3.md` (2026-06-23)

`notebooks/00_dataset_eda_v3.ipynb` (61 cell) và
`documentation/COLAB_RUN_GUIDE_v3.md` đã được tạo, khắc phục đồng thời 4
lỗi A/B/C/D nêu trên. Đã kiểm tra local nhẹ đầy đủ: `nbformat.validate()`,
`ast.parse` từng cell, byte-identity 3 module nhúng với `src/*.py`, và
chạy thực thi end-to-end (không phải mô phỏng tách rời) toàn bộ cell
non-Colab-only trên một dataset tổng hợp (synthetic) nhỏ dựng riêng cho
kiểm tra — KHÔNG phải dataset Kaggle thật, KHÔNG có huấn luyện nào diễn
ra. Assertion trực tiếp trên artifact sinh ra xác nhận cả 4 lỗi đã được
sửa đúng trong logic mới (xem `00_governance/DECISION_LOG.md` và
`CHANGELOG.md`, 2026-06-23, để biết chi tiết).

**Việc cần làm tiếp theo (đã thay bằng bước dưới, xem mục v3.1):** ~~người
dùng tải `00_dataset_eda_v3.ipynb` lên Colab, chạy "Run all" với dataset
Kaggle thật, rồi cung cấp artifact mới (`tomato_eda_artifacts_v3.zip`) cho
Claude kiểm tra trước khi sang Giai đoạn 3B.~~

## Kiểm toán Cursor + vá V3.1 (2026-06-26)

Cursor tiếp quản handoff, đọc workspace thật (không tin tuyên bố PASS cũ),
tạo `00_governance/CURSOR_HANDOFF_AUDIT.md`. Xác nhận V3.1 đã có từ
2026-06-24; SHA256 V1/V2/V3 không đổi. Vá nhỏ V3.1 để khớp handoff spec
(`ZIP_PATH` tại `eda_runs/`, `zip_path` trong metadata, `run_metadata.json`
trong ZIP cuối, `ZIP_SHA256`, kiểm tra bổ sung ở cell cuối). Kiểm tra local
synthetic PASS — **chưa chạy Colab/Kaggle thật**.

**Trạng thái rõ ràng:**

* `V2 artifacts`: **INVALID_FOR_TRAINING**
* `V3 notebook`: **NOT RUN ON REAL DATA**
* `V3.1 notebook`: **READY_FOR_COLAB_VALIDATION**

Chưa có manifest hợp lệ mới. Không tiếp tục Giai đoạn 3B.

## Bugfix `00_dataset_eda_v3.ipynb` → `00_dataset_eda_v3_1.ipynb` (2026-06-24)

Người dùng tự kiểm tra mã nguồn `00_dataset_eda_v3.ipynb` (đọc code, không
chạy trên Colab) và phát hiện 2 lỗi triển khai thật:

* **Lỗi E:** v3 ghi artifact vào cùng thư mục `colab_artifacts/manifests`
  với v2 — có nguy cơ ghi đè bằng chứng audit `INVALID_FOR_TRAINING` của
  v2.
* **Lỗi F:** `run_log.txt` được ghi TRƯỚC bước tính checksum và đóng ZIP,
  không bao giờ thật sự kết thúc bằng `STATUS=COMPLETED` phản ánh đúng
  toàn bộ pipeline đã hoàn tất.

Đã tạo `notebooks/00_dataset_eda_v3_1.ipynb` (64 cell, patch trực tiếp lên
v3, chỉ đổi cell 0/11/54–63, còn lại byte-identical với v3 — xác nhận bằng
diff) khắc phục cả hai lỗi: đường dẫn artifact riêng theo `RUN_ID` có
timestamp + cơ chế chống chạy-lại vô ý (Lỗi E); trình tự ghi an toàn 7
bước cho `run_log.txt`/`run_metadata.json`/ZIP + cell kiểm tra cuối cùng
chuyển từ Markdown sang code, raise lỗi nếu điều kiện sai (Lỗi F). Đã kiểm
tra local nhẹ đầy đủ: `nbformat.validate()`, `ast.parse` từng cell, thực
thi end-to-end toàn bộ cell non-Colab-only trên dataset tổng hợp riêng
(3 lớp × 19 ảnh/lớp = 57 ảnh) — KHÔNG phải dataset Kaggle thật, KHÔNG có
huấn luyện nào diễn ra. Assertion độc lập trên artifact sinh ra xác nhận
cả 2 lỗi đã được sửa đúng, cộng kiểm tra riêng cơ chế chống chạy-lại. Đã
xác nhận lại SHA256 của v1/v2/v3 không đổi. Tạo
`documentation/COLAB_RUN_GUIDE_v3_1.md`. Chi tiết:
`00_governance/DECISION_LOG.md` và `CHANGELOG.md` (2026-06-24).

---

## Phase 3B.0 — CANONICAL EDA REGISTRATION + TRAINING IMPLEMENTATION (2026-06-26)

Canonical EDA run verified and registered. Training implementation complete.

**Canonical Run:**
- Run ID: v3_1_1_20260626T064606Z
- ZIP SHA256: 052f2326b6fa9d901b208296097ae4c391736dcf7a91baff5404bb7ccd3cbbbf (VERIFIED)
- run_metadata.status: completed
- split_validation_report.status: PASS
- source_group_split_validation.status: PASS
- 0 source-group crossings between all split pairs

**New files created (2026-06-26):**
- 00_governance/CANONICAL_EDA_RUN.md — canonical run record
- 00_governance/TRAINING_PROTOCOL_v1.md — preregistered training protocol
- 00_governance/EVALUATION_PROTOCOL_v1.md — preregistered evaluation protocol
- src/data_pipeline.py, src/model_builders.py, src/training_utils.py,
  src/evaluation_utils.py, src/artifact_utils.py — shared training modules
- notebooks/01_custom_cnn.ipynb, 02_mobilenetv2.ipynb, 03_efficientnetb0.ipynb
- documentation/COLAB_TRAINING_GUIDE_v1.md

**Trạng thái rõ ràng:**
- V2 artifacts: INVALID_FOR_TRAINING
- V3.1.1 canonical run: CANONICAL_FOR_TRAINING
- Training results: NOT YET AVAILABLE

## Phase 3B.3 — Pre-full protocol patch (2026-06-26)

**Trạng thái (cập nhật CV-1, 2026-07-10):** `READY_FOR_FULL_TRAINING` (technical gate).
Smoke v1.3 verified: `SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md`.

**Trạng thái gốc (2026-06-26):** `READY_FOR SHORT TRANSFER SMOKE VERIFICATION`

Audit bundle `phase3b_smoke_v1_2_artifacts_20260626T163910Z.zip` (SHA256 verified):
Issues A–C PASS, smoke pipeline PASS, FULL TRAINING HOLD (Issues D–E). Fixes in v1_3:

- Issue D: `early_stopping_patience=10` aligned with `TRAINING_PROTOCOL_v1.md` §8
- Issue E: stage-specific parameter accounting + model summaries
- Checkpoint: global best `val_loss` across stage 1 and fine-tune

**Use on Colab:** `*_v1_3.ipynb` + `COLAB_TRAINING_GUIDE_v1_3.md`

**Full training:** NOT STARTED

## Phase 3B.2 — Smoke evaluation + stage config fix (2026-06-26)

**Trạng thái:** `READY_TO_RERUN THREE SHORT SMOKE TESTS`

Audit bundle `phase3b_smoke_artifacts_20260626T154137Z.zip` (SHA256 verified):
pipeline PASS, readiness CONDITIONAL. Fixes in v1_2 notebooks:

- Issue A: `num_test_images` now matches actual smoke test row count
- Issue B: smoke test selects source groups (all images per group; multi-image required)
- Issue C: transfer smoke fine-tune capped at 2 epochs via explicit stage config

**Use on Colab:** `*_v1_2.ipynb` + `COLAB_TRAINING_GUIDE_v1_2.md`

**Full training:** NOT STARTED

## Phase 3B.1 — Environment API fix (2026-06-26)

**Trạng thái:** `READY_TO_RERUN CUSTOM CNN SMOKE ON COLAB GPU`

Custom CNN smoke (`custom_cnn_smoke_seed42_20260626T144907Z`) completed training
and evaluation but failed at `environment.json` export due to API mismatch between
notebook call site and `src.training_utils.capture_environment` (legacy no-arg API).

**Use for Colab:** notebooks `*_v1_1.ipynb` + `COLAB_TRAINING_GUIDE_v1_1.md`.

**Failed run (retain, do not report):**
- `custom_cnn_smoke_seed42_20260626T144907Z` → `FAILED_SMOKE_ENVIRONMENT_EXPORT`

**Bước tiếp theo:** Re-sync `src/` to Drive, run `01_custom_cnn_v1_1.ipynb` smoke on Colab GPU.

## Có kết quả thực nghiệm thật chưa?

**CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ.**

Không có bảng accuracy/F1/confusion matrix nào trong dự án này là số liệu
thật cho đến khi Giai đoạn 5 hoàn tất. Xem `00_governance/RESULT_REGISTRY.md`.

## File theo dõi liên quan

* `00_governance/PROJECT_PLAN.md` — kế hoạch tổng thể.
* `00_governance/CHECKPOINTS.md` — chi tiết tiến độ từng giai đoạn.
* `00_governance/DECISION_LOG.md` — quyết định kỹ thuật.
* `00_governance/CURSOR_HANDOFF_AUDIT.md` — kiểm toán workspace (Cursor, 2026-06-26).
* `00_governance/CANONICAL_EDA_RUN.md` — canonical EDA run record (Phase 3B.0).
* `00_governance/TRAINING_PROTOCOL_v1.md` — training protocol (Phase 3B.0).
* `00_governance/EVALUATION_PROTOCOL_v1.md` — evaluation protocol (Phase 3B.0).
* `00_governance/CV_PROJECT_SCOPE.md` — Computer Vision scope freeze (CV-1).
* `00_governance/SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md` — smoke v1.3 evidence audit (CV-1).
* `00_governance/PROTOCOL_IMPLEMENTATION_RECONCILIATION_CV1.md` — protocol vs code (CV-1).
* `00_governance/ARTIFACT_SCHEMA_v1_3.md` — per-run artifact layout (CV-1).
