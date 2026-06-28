# CANONICAL_EDA_RUN.md

> **Tạo:** 2026-06-26  
> **Trạng thái:** `CANONICAL_FOR_TRAINING`  
> **Không được chỉnh sửa file này sau khi đã đăng ký.**

---

## 1. Thông tin run

| Trường | Giá trị |
|---|---|
| `run_id` | `v3_1_1_20260626T064606Z` |
| `notebook_version` | `v3_1_1` |
| `dataset_slug` | `kaustubhb999/tomatoleaf` |
| `split_seed` | `42` |
| `started_at_utc` | `2026-06-26T06:46:06.554583+00:00` |
| `completed_at_utc` | `2026-06-26T07:24:19.806067+00:00` |
| `run_metadata.status` | `completed` |

---

## 2. Canonical ZIP

| Trường | Giá trị |
|---|---|
| Tên file | `tomato_eda_artifacts_v3_1_1_20260626T064606Z.zip` |
| Đường dẫn trong project | `colab_artifacts/eda_runs/tomato_eda_artifacts_v3_1_1_20260626T064606Z.zip` |
| SHA256 (xác minh 2026-06-26) | `052f2326b6fa9d901b208296097ae4c391736dcf7a91baff5404bb7ccd3cbbbf` |

---

## 3. Đường dẫn manifest (canonical — không được tái tạo)

Tất cả đường dẫn tương đối với project root:

```text
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/train_manifest.csv
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/val_manifest.csv
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/test_manifest.csv
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/class_mapping.json
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/split_summary.json
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/split_validation_report.json
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/run_metadata.json
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/eda_artifacts/source_group_split_validation.json
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/eda_artifacts/dataset_inventory.csv
colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/eda_artifacts/source_lineage_report.csv
```

---

## 4. Validation statuses (xác minh trực tiếp)

| File | Status |
|---|---|
| `run_metadata.json` | `completed` |
| `split_validation_report.json` | `PASS` |
| `source_group_split_validation.json` | `PASS` |

---

## 5. Số lượng ảnh và source group

| Split | Ảnh | Source groups |
|---|---|---|
| train | 7 596 | 6 862 |
| val | 1 628 | 1 479 |
| test | 1 629 | 1 481 |
| **Tổng** | **10 853** | **9 822** |

Ảnh bị loại trước khi split: 147 (exact-duplicate non-representative; không có ảnh corrupt; không có label-conflict group).

---

## 6. Phân bố lớp (train)

| Lớp | Class index | Ảnh train |
|---|---|---|
| Tomato___Bacterial_spot | 0 | 770 |
| Tomato___Early_blight | 1 | 764 |
| Tomato___Late_blight | 2 | 768 |
| Tomato___Leaf_Mold | 3 | 761 |
| Tomato___Septoria_leaf_spot | 4 | 768 |
| Tomato___Spider_mites Two-spotted_spider_mite | 5 | 768 |
| Tomato___Target_Spot | 6 | 770 |
| Tomato___Tomato_Yellow_Leaf_Curl_Virus | 7 | 770 |
| Tomato___Tomato_mosaic_virus | 8 | 692 |
| Tomato___healthy | 9 | 765 |

Min/max: 692 / 770 (tỉ lệ mất cân bằng nhẹ ~1.11×).

---

## 7. Source group summary

| Chỉ số | Giá trị |
|---|---|
| Tổng source groups duy nhất | 9 828 |
| Source groups có >1 ảnh | 661 |
| Ảnh trong groups có >1 ảnh | 1 833 |
| Parse method: `no_augmentation_prefix` | 9 828 |
| Parse method: `stripped_prefix_and_uuid_suffix` | 1 172 |
| Parse fallback cases | 0 |

---

## 8. Kết quả audit độc lập

| Trường | Giá trị |
|---|---|
| Tên file audit | `INDEPENDENT_AUDIT_TOMATO_EDA_V3_1_1_20260626.md` |
| Ngày audit | 2026-06-26 |
| Kết luận | `PASS WITH METHODOLOGICAL CONDITIONS` |
| Verdict | `MANIFESTS VALID FOR TRAINING DESIGN` |

**Điều kiện phương pháp (methodological conditions):**

1. `Tomato___Tomato_mosaic_virus` chứa nhiều biến thể tương quan trong cùng source group — **bắt buộc** dùng source-group-level evaluation bên cạnh image-level evaluation.
2. 147 ảnh bị loại khỏi split (non-representative duplicate) — **bắt buộc** báo cáo rõ số ảnh thực sự được dùng cho training/val/test.
3. Không được thêm class weighting dựa trên source-group imbalance vào primary experiment.

---

## 9. Split algorithm

```
Group-aware greedy stratified split v3
Đơn vị: source_group_id (không thể tách)
Seed: 42
Tỉ lệ mục tiêu: 70/15/15
Tỉ lệ thực tế: 69.99% / 15.00% / 15.01%
```

---

## 10. Chính sách sử dụng canonical manifests

1. **Không được chỉnh sửa hoặc tái tạo** các file manifest trong mục 3.
2. Tất cả notebook huấn luyện (01–03) **bắt buộc** đọc từ đúng ba file CSV trên.
3. Không được gọi `train_test_split`, tạo split ngẫu nhiên mới, hoặc di chuyển ảnh giữa split.
4. Không được dùng partition `train/`/`val/` gốc của Kaggle thay cho canonical manifests.
5. Test set chỉ được evaluate **sau** khi toàn bộ recipe huấn luyện đã được cố định dựa trên train/val.
6. Không chọn checkpoint, tune hyperparameter, hoặc thay đổi kiến trúc dựa trên kết quả test.

Xem chi tiết: `00_governance/TRAINING_PROTOCOL_v1.md` và `00_governance/EVALUATION_PROTOCOL_v1.md`.

---

## 11. Ngày nhập + xác minh

| Sự kiện | Ngày | Kết quả |
|---|---|---|
| Canonical ZIP đặt vào project | 2026-06-26 | — |
| SHA256 xác minh | 2026-06-26 | **MATCH** |
| Manifest statuses xác minh | 2026-06-26 | **PASS** |
| Image/source-group counts ghi lại | 2026-06-26 | — |
| Canonical registration hoàn tất | 2026-06-26 | `CANONICAL_FOR_TRAINING` |
