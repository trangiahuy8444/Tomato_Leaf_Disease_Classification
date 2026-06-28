# TRAINING_PROTOCOL_v1.md — Giao thức huấn luyện preregistered

> **Phiên bản:** v1  
> **Tạo:** 2026-06-26  
> **Trạng thái:** PREREGISTERED — áp dụng cho Notebook 01–03  
> **Không được thay đổi sau khi có bất kỳ kết quả training thật nào.**

---

## 1. Canonical data

| Trường | Giá trị |
|---|---|
| Canonical run | `v3_1_1_20260626T064606Z` |
| Train manifest | `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/train_manifest.csv` |
| Val manifest | `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/val_manifest.csv` |
| Test manifest | `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/test_manifest.csv` |
| Class mapping | `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/class_mapping.json` |

**Bất biến:** Không được tái tạo split, không được gọi `train_test_split`.

---

## 2. Models

| Model | Notebook | Chiến lược |
|---|---|---|
| Custom CNN | `01_custom_cnn.ipynb` | Huấn luyện từ đầu |
| MobileNetV2 | `02_mobilenetv2.ipynb` | Transfer learning (ImageNet) |
| EfficientNetB0 | `03_efficientnetb0.ipynb` | Transfer learning (ImageNet) |

---

## 3. Seeds

```python
SEEDS = [42, 123, 2026]
```

Mỗi seed là một run độc lập. Mỗi model được chạy với đủ 3 seed trước khi so sánh.

---

## 4. Input

```python
INPUT_SHAPE = (224, 224, 3)  # RGB
```

Áp dụng đồng nhất cho cả 3 model. Model-specific preprocessing (rescaling/normalization) được phép nhưng **bắt buộc ghi lại rõ ràng**.

---

## 5. Class weighting

**Primary experiment: KHÔNG dùng class weighting.**

Lý do:
- Tỉ lệ mất cân bằng nhẹ (min/max = 692/770 ≈ 1.11×), không đủ để justify weighted loss.
- Class weighting dựa trên image counts mà không tính source-group imbalance sẽ tạo thiên lệch ẩn.
- Source-group imbalance **không được** chuyển ngầm thành class weights trong primary experiment.

Thí nghiệm weighted sensitivity muốn chạy phải được preregister riêng trước khi chạy.

---

## 6. Augmentation (chỉ áp dụng cho training data)

Áp dụng **đồng nhất** cho cả 3 model, chạy online sau khi load ảnh:

| Phép augment | Tham số |
|---|---|
| Horizontal flip | random, p=0.5 |
| Rotation | ±10° |
| Width/height translation | ±5% |
| Zoom | ±10% |
| Contrast adjustment | ±10% |

**Không áp dụng:**

- Vertical flip
- Hue/saturation mạnh
- Aggressive crop
- Rotation > ±10°
- Augmentation trên val hoặc test

---

## 7. Batch size

```python
BATCH_SIZE = 32
```

---

## 8. Checkpoint selection

| Tham số | Giá trị |
|---|---|
| Monitor | `val_loss` |
| Mode | `min` |
| Save best only | `True` |
| Restore best weights | `True` |
| Early stopping monitor | `val_loss` |
| Early stopping patience | **10 epochs** |
| Early stopping restore best | `True` |
| Transfer checkpoint policy | Global best `val_loss` across stage 1 **and** fine-tune (Phase 3B.3 clarification) |

**Không được dùng test metric để chọn checkpoint.**

---

## 9. Epoch budgets

| Phase | Custom CNN | MobileNetV2 (frozen) | MobileNetV2 (fine-tune) | EfficientNetB0 (frozen) | EfficientNetB0 (fine-tune) |
|---|---|---|---|---|---|
| Max epochs | 80 | 30 | 30 | 30 | 30 |

Với early stopping patience=10, training sẽ dừng sớm hơn nếu `val_loss` không cải thiện.

---

## 10. Optimizer

| Model | Phase | Optimizer | Learning rate |
|---|---|---|---|
| Custom CNN | Full | Adam | 1e-3 |
| MobileNetV2 | Frozen (stage 1) | Adam | 1e-3 |
| MobileNetV2 | Fine-tune (stage 2) | Adam | 1e-5 |
| EfficientNetB0 | Frozen (stage 1) | Adam | 1e-3 |
| EfficientNetB0 | Fine-tune (stage 2) | Adam | 1e-5 |

Lý do dùng learning rate thấp hơn ở stage fine-tune: tránh phá vỡ trọng số pretrained.

---

## 11. Transfer learning policy

### MobileNetV2

**Stage 1 — Frozen feature extraction:**
- Load `tf.keras.applications.MobileNetV2(include_top=False, weights="imagenet")`
- Đóng băng toàn bộ base model (`base_model.trainable = False`)
- Thêm classifier head: GlobalAveragePooling2D → Dense(256, relu) → Dropout(0.3) → Dense(NUM_CLASSES, softmax)
- Train đến khi `val_loss` plateau (hoặc max 30 epochs)

**Stage 2 — Fine-tuning:**
- Mở khóa **50 layer cuối** của base model
- Giữ BatchNormalization layers ở chế độ inference (`layer.trainable = False` cho từng BN layer)
- Train thêm tối đa 30 epochs với LR=1e-5
- **Checkpoint cuối cùng cho inference:** chọn checkpoint có `val_loss` thấp nhất trên **toàn bộ quá trình hai stage** (stage 1 hoặc fine-tune), không chỉ stage 2

**Quyết định unfreezing cố định TRƯỚC khi evaluate test.**

### EfficientNetB0

**Stage 1 — Frozen feature extraction:**
- Load `tf.keras.applications.EfficientNetB0(include_top=False, weights="imagenet")`
- Đóng băng toàn bộ base model
- Thêm classifier head: GlobalAveragePooling2D → BatchNormalization → Dense(256, relu) → Dropout(0.4) → Dense(NUM_CLASSES, softmax)
- Train tối đa 30 epochs

**Stage 2 — Fine-tuning:**
- Mở khóa **toàn bộ base model** (EfficientNetB0 nhỏ, ~5.3M params, fine-tune toàn phần chấp nhận được)
- Giữ BatchNormalization layers ở inference mode
- Train tối đa 30 epochs với LR=1e-5
- **Checkpoint cuối cùng cho inference:** chọn checkpoint có `val_loss` thấp nhất trên **toàn bộ quá trình hai stage** (stage 1 hoặc fine-tune), không chỉ stage 2

---

## 12. Preprocessing (model-specific)

| Model | Preprocessing |
|---|---|
| Custom CNN | Rescale pixel về [0, 1] (`/ 255.0`) |
| MobileNetV2 | `tf.keras.applications.mobilenet_v2.preprocess_input` (scale [-1, 1]) |
| EfficientNetB0 | `tf.keras.applications.efficientnet.preprocess_input` (scale [-1, 1]) |

Preprocessing áp dụng **trước** augmentation cho MobileNetV2/EfficientNetB0; sau augmentation cho Custom CNN vì augmentation trên pixel [0,255] tự nhiên hơn.

---

## 13. Test protocol

Test set chỉ được chạy predict **sau** khi:
1. Toàn bộ recipe huấn luyện (architecture, LR, unfreezing depth, patience) đã cố định dùng train/val.
2. Best checkpoint đã được chọn dựa trên `val_loss`.
3. Không có thay đổi nào được phép sau khi nhìn thấy test results.

---

## 14. Smoke mode

```python
RUN_MODE = "smoke"
```

- Dùng tối đa 50 ảnh/class từ train (tổng ≤ 500 ảnh).
- 2 epochs.
- Verify: load → forward pass → checkpoint → predict → artifact export.
- Artifact **bắt buộc** chứa `run_mode=smoke` và `NOT_FOR_REPORTING`.
- Kết quả smoke **không được đăng ký** vào RESULT_REGISTRY.md.

---

## 15. Full mode

```python
RUN_MODE = "full"
```

- Dùng toàn bộ canonical train/val rows.
- 3 seeds, chạy tuần tự hoặc song song (mỗi seed là một run độc lập).
- Evaluate test sau khi best checkpoint mỗi seed đã được chọn.

---

## 16. Lịch sử phiên bản

| Phiên bản | Ngày | Thay đổi |
|---|---|---|
| v1 | 2026-06-26 | Tạo mới (preregistered) |
