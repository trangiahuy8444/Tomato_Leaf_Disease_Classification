# EVALUATION_PROTOCOL_v1.md — Giao thức đánh giá preregistered

> **Phiên bản:** v1  
> **Tạo:** 2026-06-26  
> **Trạng thái:** PREREGISTERED — áp dụng cho Notebook 01–03  
> **Không được thay đổi sau khi có bất kỳ kết quả test thật nào.**

---

## 1. Hai cấp đánh giá bắt buộc

Audit độc lập yêu cầu **cả hai** cấp dưới đây vì `Tomato___Tomato_mosaic_virus`
chứa nhiều biến thể tương quan trong cùng source group.

---

## 2. Level A — Image-level evaluation

### 2.1 Đơn vị đánh giá

Mỗi ảnh là một điểm dữ liệu độc lập trong tính toán metric.

### 2.2 Metrics bắt buộc

| Metric | Ghi chú |
|---|---|
| Accuracy | Tỉ lệ ảnh đúng / tổng ảnh |
| Macro Precision | Trung bình không gia quyền theo lớp |
| Macro Recall | Trung bình không gia quyền theo lớp |
| Macro F1 | Trung bình không gia quyền theo lớp |
| Weighted Precision | Gia quyền theo số ảnh mỗi lớp |
| Weighted Recall | Gia quyền theo số ảnh mỗi lớp |
| Weighted F1 | Gia quyền theo số ảnh mỗi lớp |
| Per-class Precision/Recall/F1/Support | 10 lớp |
| Confusion matrix | 10×10, raw counts |

### 2.3 Chỉ số chính để so sánh model

```
Primary: Test Macro F1 (image-level)
Secondary: Test Accuracy (image-level)
```

---

## 3. Level B — Source-group-level evaluation

### 3.1 Mục đích

Đánh giá mô hình ở cấp độ thực thể thật (source image gốc), không bị inflate
bởi các biến thể augmentation của cùng nguồn nằm trong test set.

### 3.2 Quy trình tính

1. Lấy **predicted class probabilities** cho mọi ảnh test (vector softmax, shape=[N_test, 10]).
2. Gom nhóm các ảnh theo `source_group_id`.
3. **Tính trung bình (mean) xác suất** trong mỗi source group → vector trung bình (shape=[10]).
4. Dùng `argmax` trên vector trung bình → một nhãn dự đoán cho mỗi source group.
5. Kiểm tra: mọi ảnh trong một source group **phải cùng một ground-truth class**.
   - Nếu vi phạm: raise lỗi (đây không nên xảy ra với canonical manifests đã pass validation).
6. Tính metrics trên tập (source_group_prediction, source_group_true_label).

**Không dùng majority vote** làm aggregation chính. Dùng **mean probability**.

### 3.3 Metrics bắt buộc (giống Level A nhưng trên source groups)

Tất cả metrics trong mục 2.2 áp dụng tương tự, trên số lượng source groups.

### 3.4 Bắt buộc báo cáo số lượng

```
Số ảnh test:              1629
Số source groups test độc lập: 1481
```

---

## 4. Output artifacts bắt buộc (mỗi seed)

| File | Mô tả |
|---|---|
| `test_predictions_image_level.csv` | image_id, relative_path, class_name, true_label, predicted_label, prob_class_0..9, source_group_id, seed, model_name |
| `test_predictions_source_group_level.csv` | source_group_id, class_name, true_label, predicted_label, mean_prob_class_0..9, num_images, seed, model_name |
| `image_level_metrics.json` | Accuracy, Macro P/R/F1, Weighted P/R/F1 |
| `source_group_level_metrics.json` | Cùng metrics trên source groups |
| `classification_report_image_level.csv` | Per-class metrics |
| `classification_report_source_group_level.csv` | Per-class trên source groups |
| `confusion_matrix_image_level.png` | 10×10 |
| `confusion_matrix_source_group_level.png` | 10×10 |

---

## 5. Aggregation cuối (multi-seed)

Sau khi có đủ 3 seed:

- Báo cáo mean ± std của mỗi metric trên 3 seed.
- Không chọn "best seed" làm kết quả chính — dùng mean.
- Notebook 04 (so sánh) sẽ đọc artifacts từ cả 3 seed của cả 3 model.

---

## 6. Chỉ số không được dùng để ra quyết định kỹ thuật

- Không dùng test metrics để chọn checkpoint (→ dùng val_loss).
- Không dùng test metrics để quyết định unfreezing depth hay learning rate.
- Không "chọn lại" architecture dựa trên kết quả test.

---

## 7. Lịch sử phiên bản

| Phiên bản | Ngày | Thay đổi |
|---|---|---|
| v1 | 2026-06-26 | Tạo mới (preregistered) |
