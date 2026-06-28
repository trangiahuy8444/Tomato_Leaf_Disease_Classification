# CURSOR_HANDOFF_AUDIT.md — Kiểm toán workspace trước V3.1

> **Ngày kiểm toán:** 2026-06-26  
> **Người thực hiện:** Cursor (tiếp quản handoff từ Claude)  
> **Phạm vi:** Giai đoạn A — đọc file thật, không sửa V1/V2/V3 trong bước audit

---

## 1. Tồn tại / thiếu file bắt buộc

| File | Trạng thái |
|---|---|
| `TOMATO_LEAF_PROJECT_CHAT_HANDOFF_20260623.md` | **THIẾU** — không có trong workspace |
| `notebooks/00_dataset_eda.ipynb` (V1) | Có |
| `notebooks/00_dataset_eda_v2.ipynb` (V2) | Có |
| `notebooks/00_dataset_eda_v3.ipynb` (V3) | Có |
| `notebooks/00_dataset_eda_v3_1.ipynb` (V3.1) | Có (đã tồn tại từ 2026-06-24; Cursor vá thêm 2026-06-26) |
| `documentation/COLAB_RUN_GUIDE_v3.md` | Có |
| `documentation/COLAB_RUN_GUIDE_v3_1.md` | Có (cập nhật nhẹ 2026-06-26) |
| `00_governance/DECISION_LOG.md` | Có |
| `00_governance/RESULT_REGISTRY.md` | Có |
| `00_governance/EXPERIMENT_RULES.md` | Có |
| `00_governance/ARTIFACT_SCHEMA.md` | Có |
| `PROJECT_STATUS.md` | Có |
| `CHANGELOG.md` | Có |
| `src/config.py` | Có |
| `src/data_utils.py` | Có |
| `src/reproducibility.py` | Có |
| `src/visualization_utils.py` | Có |

**Kết luận:** File handoff gốc `TOMATO_LEAF_PROJECT_CHAT_HANDOFF_20260623.md` thiếu, nhưng các file kỹ thuật cốt lõi đều có. Không dừng — tiếp tục với nguồn thật trong workspace.

---

## 2. SHA256 notebook và guide

| File | SHA256 |
|---|---|
| `notebooks/00_dataset_eda.ipynb` (V1) | `b0c11e248441e75ad361c80d3ea28bcc996ea8b26b921ec2b2578da1ab53b5e2` |
| `notebooks/00_dataset_eda_v2.ipynb` (V2) | `6778e318041fca1e5bc1e481bfed30dfd9a11ecf23ba98eb35f7f7d0aba139c9` |
| `notebooks/00_dataset_eda_v3.ipynb` (V3) | `8ea08a0b439afb8228718555b4ff94dedf891597c52c1a59e4b27ae38829f4ef` |
| `documentation/COLAB_RUN_GUIDE_v3.md` | `1c5cd983419e666510f2719f4574edb8cbbdf51be19902250897d4ed15b68825` |
| `notebooks/00_dataset_eda_v3_1.ipynb` (V3.1, sau vá Cursor) | `5f632f01659fd4ce67713aa9e0656cfdc43427ddf445c0630680e9d1ecffb2ee` |
| `documentation/COLAB_RUN_GUIDE_v3_1.md` (sau cập nhật) | `751219d080efdaa6baa49bde9098ab851237759305d191191bb677cbaa20c4c3` |

**SHA256 V1/V2/V3 trước và sau phiên Cursor:** không đổi (xác nhận bằng hash ở trên).

---

## 3. V3 — số cell và output

| Thuộc tính | Giá trị |
|---|---|
| Số cell | **61** |
| Cell có output cũ | **0** |
| `execution_count` khác `None` | **0** |

---

## 4. V3.1 — số cell và output

| Thuộc tính | Giá trị |
|---|---|
| Số cell | **64** (+3 so với V3: setup RUN_ID, Bước 18.1 finalize, Bước 19 code verify) |
| Cell có output cũ | **0** |
| `execution_count` khác `None` | **0** |
| Cell cuối | **CODE** (không phải Markdown) |

---

## 5. Đường dẫn artifact V3 (hiện tại trong mã nguồn)

```text
MANIFEST_DIR = PROJECT_ROOT / "colab_artifacts" / "manifests"
EDA_ARTIFACT_DIR = MANIFEST_DIR / "eda_artifacts"
ZIP (Bước 18) = PROJECT_ROOT / "tomato_eda_artifacts_v3.zip"
```

**Nguy cơ ghi đè V2:** Có — `MANIFEST_DIR` trùng đường dẫn legacy mà `00_dataset_eda_v2.ipynb` đã dùng.

---

## 6. Đường dẫn artifact V3.1 (sau vá)

```text
RUN_ID = f"v3_1_{UTC timestamp}"
RUN_ROOT = PROJECT_ROOT / "colab_artifacts" / "eda_runs" / RUN_ID
MANIFEST_DIR = RUN_ROOT / "manifests"
EDA_ARTIFACT_DIR = MANIFEST_DIR / "eda_artifacts"
RUN_METADATA_PATH = RUN_ROOT / "run_metadata.json"
ZIP_PATH = PROJECT_ROOT / "colab_artifacts" / "eda_runs" / f"tomato_eda_artifacts_{RUN_ID}.zip"

LEGACY_V2_MANIFEST_DIR = PROJECT_ROOT / "colab_artifacts" / "manifests"
assert MANIFEST_DIR != LEGACY_V2_MANIFEST_DIR
```

---

## 7. Thứ tự finalize — V3 (thực tế trong mã)

| Bước | Hành động |
|---|---|
| 1–15 | Inventory, split, validation, ghi artifact nội dung |
| **16** | Ghi `run_log.txt` (toàn bộ `RUN_LOG_LINES` tích lũy) |
| **17** | Tính checksum → ghi `artifact_checksums.json` (bao gồm `run_log.txt`) |
| **18** | Tạo ZIP (`tomato_eda_artifacts_v3.zip`) |
| Cuối | Cell **Markdown** tuyên bố hoàn tất (không xác minh bằng code) |

**V3 có ghi `STATUS=COMPLETED` vào `run_log.txt`?** **KHÔNG** — grep toàn notebook: không có chuỗi `STATUS=COMPLETED` hay `COMPLETED` trong code ghi log. `run_log.txt` chỉ chứa các dòng `log(...)` tích lũy trong quá trình chạy.

---

## 8. Thứ tự finalize — V3.1 (thực tế trong mã)

| Bước | Hành động |
|---|---|
| 1–15 | Giữ nguyên logic V3 (source-lineage, split, artifact) |
| **16** | Ghi `run_log.txt` **bản nháp** (chưa có `STATUS=COMPLETED`) |
| **17** | Checksum artifact bất biến; loại trừ `run_log.txt`, `run_metadata.json`, `artifact_checksums.json` |
| **18** | Tạo ZIP **nháp** |
| **18.1** | Ghi log cuối (`VALIDATION_COMPLETED`, `ARTIFACT_EXPORT_COMPLETED`, `CHECKSUM_GENERATION_COMPLETED`, `ZIP_CREATION_COMPLETED`, `ZIP_PATH=...`, `STATUS=COMPLETED`) → cập nhật `run_metadata.json` (`status=completed`) → copy `run_metadata.json` vào `MANIFEST_DIR` → tạo lại ZIP cuối → `testzip()` + kiểm tra file bắt buộc → in `ZIP_SHA256=...` |
| **19** | Cell CODE đọc lại từ đĩa; chỉ in `EDA V3.1 COMPLETED SUCCESSFULLY` nếu mọi điều kiện PASS |

---

## 9. Logic source-lineage V3 — có trong code thật?

| Thành phần | Trong `00_dataset_eda_v3.ipynb`? |
|---|---|
| Kiểm kê toàn bộ dataset package (`build_inventory_v3`) | Có |
| `source_partition` | Có |
| `parse_source_basename` / `compute_source_group_id` | Có |
| `source_group_id` / `source_group_method` | Có |
| Exact duplicate representative (`selected_for_split`) | Có |
| Split theo `source_group_id` (`group_aware_stratified_split_v3`) | Có |
| `validate_source_group_split` (assert không crossing) | Có |
| Near-duplicate chỉ chẩn đoán (`perceptual_hash_dhash`, cùng class, không union-find) | Có |
| `dataset_tree_summary` / `dataset_partition_summary` | Có |
| `source_group_class_comparison_table` | Có |

**Kết luận:** Logic source-lineage **tồn tại trong code V3**, không chỉ trong tài liệu. V3.1 giữ nguyên các hàm này (nhúng qua `%%writefile eda_src/data_utils.py`).

---

## 10. Vấn đề đã xác nhận và khắc phục trong V3.1

| ID | V3 | V3.1 |
|---|---|---|
| **Lỗi E** — ghi đè `colab_artifacts/manifests/` (V2) | Có nguy cơ | Đã sửa: `eda_runs/<RUN_ID>/` + assert legacy |
| **Lỗi F** — `run_log.txt` trước checksum/ZIP; không có `STATUS=COMPLETED` thật | Có | Đã sửa: finalize ở Bước 18.1 |
| Cell cuối Markdown (không xác minh) | Có | Đã sửa: Bước 19 CODE |
| `run_metadata.json` vòng đời `running` → `completed` | Không có | Có |
| ZIP SHA256 in ra console | Không | Có (Bước 18.1) |
| `run_metadata.json` trong ZIP cuối | Không | Có (copy vào `MANIFEST_DIR` trước khi nén) |

---

## 11. Vá bổ sung Cursor (2026-06-26)

Trên bản V3.1 có sẵn (2026-06-24), Cursor vá thêm để khớp handoff spec:

1. `ZIP_PATH` đặt tại `colab_artifacts/eda_runs/tomato_eda_artifacts_{RUN_ID}.zip` (không nằm trong `<RUN_ID>/`).
2. `run_metadata.json` thêm trường `zip_path`.
3. `LEGACY_V2_MANIFEST_DIR` + assert tường minh.
4. `artifact_checksums.json` → `excluded_files` dùng lý do ngắn theo schema handoff.
5. Kiểm tra file bắt buộc trong ZIP + `split_validation_report.status == PASS` ở cell cuối.

---

## 12. Trạng thái manifest

| Phiên bản | Trạng thái |
|---|---|
| V2 artifacts | `INVALID_FOR_TRAINING — SOURCE-LINEAGE LEAKAGE` |
| V3 notebook | `NOT RUN ON REAL DATA` |
| V3.1 notebook | `READY_FOR_COLAB_VALIDATION` (kiểm tra local synthetic PASS; chưa chạy Kaggle/Colab) |

**Chưa có manifest hợp lệ mới** cho đến khi người dùng chạy `00_dataset_eda_v3_1.ipynb` trên Colab với dataset thật và artifact được audit độc lập.

---

## 13. Giới hạn kiểm tra local (2026-06-26)

Đã chạy trên sandbox (Python 3.14 + venv):

- `nbformat.validate()` — PASS
- `ast.parse()` mọi cell code (bỏ qua magic `%%`, `%`, `!`) — PASS
- Không output cũ; `execution_count=None` — PASS
- SHA256 V1/V2/V3 không đổi — PASS
- `parse_source_basename` + `group_aware_stratified_split_v3` + `validate_source_group_split` trên dataframe synthetic — PASS
- Phát hiện source-group crossing trên synthetic — PASS

**Chưa kiểm tra (cần Colab + Kaggle thật):**

- Toàn pipeline 19 bước trên `kaustubhb999/tomatoleaf`
- `source_group_split_validation.json` / `split_validation_report.json` trên dữ liệu thật
- ZIP cuối ~32 file với checksum thật
- `ZIP_SHA256` trên artifact production

**Synthetic/local test PASS ≠ Kaggle/Colab real run PASS.**
