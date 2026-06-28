# Hướng dẫn huấn luyện FULL trên máy local có GPU

> **Phiên bản:** v1  
> **Ngày:** 2026-06-28  
> **Áp dụng cho:** `01_custom_cnn_v1_3.ipynb`, `02_mobilenetv2_v1_3.ipynb`, `03_efficientnetb0_v1_3.ipynb`  
> **Chế độ:** `RUN_MODE = "full"`  
> **Giao thức:** `00_governance/TRAINING_PROTOCOL_v1.md`

---

## 1. Mục đích

Tài liệu này hướng dẫn clone dự án từ GitHub, cài môi trường GPU trên máy local, và chạy **huấn luyện thật** (`RUN_MODE = "full"`) cho cả 3 mô hình với đủ 3 seed `[42, 123, 2026]`.

**Điều kiện bắt buộc trước khi chạy full:** smoke test v1.3 đã PASS trên Colab cho cả 3 notebook (xem `documentation/COLAB_TRAINING_GUIDE_v1_3.md`). Không chạy full nếu smoke chưa hoàn tất với `STATUS=COMPLETED`.

---

## 2. Tổng quan quy trình

```text
Máy Mac (hiện tại)                Máy GPU (local)
─────────────────────             ─────────────────────────────────
git push → GitHub        →        git clone
                                  pip install -r requirements_local_gpu.txt
                                  kaggle datasets download (dataset)
                                  sửa PROJECT_ROOT trong notebook
                                  RUN_MODE = "full"
                                  chạy 01 → 02 → 03 (v1_3)
                                  nén artifact → scp / Drive / push branch
```

---

## 3. Clone dự án từ GitHub

Trên máy có GPU:

```bash
git clone https://github.com/<USERNAME>/Tomato_Leaf_Disease_Classification.git
cd Tomato_Leaf_Disease_Classification
```

Sau khi clone, kiểm tra manifest canonical đã có sẵn:

```bash
ls colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/
# Phải thấy: train_manifest.csv, val_manifest.csv, test_manifest.csv, class_mapping.json
```

Manifest này **không được tái tạo** — training đọc trực tiếp từ đây (7 596 train / 1 628 val / 1 629 test).

---

## 4. Cài môi trường Python + GPU

### 4.1. Yêu cầu phần cứng / driver

- GPU NVIDIA với driver CUDA hỗ trợ TensorFlow 2.15+ (thường ≥ CUDA 12.x)
- RAM ≥ 16 GB khuyến nghị
- Ổ trống ≥ 15 GB (dataset ~2 GB + checkpoint + log)

Kiểm tra GPU:

```bash
nvidia-smi
```

### 4.2. Tạo virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

pip install --upgrade pip
pip install -r requirements_local_gpu.txt
```

### 4.3. Xác nhận TensorFlow nhận GPU

```bash
python -c "import tensorflow as tf; print(tf.__version__); print(tf.config.list_physical_devices('GPU'))"
```

Kết quả mong đợi: in ra ít nhất một thiết bị `GPU`. Nếu danh sách rỗng, xem mục **10. Troubleshooting**.

### 4.4. Đăng ký kernel Jupyter (tuỳ chọn)

```bash
python -m ipykernel install --user --name tomato-gpu --display-name "Tomato GPU"
jupyter lab
```

---

## 5. Tải dataset Kaggle

Dataset: [`kaustubhb999/tomatoleaf`](https://www.kaggle.com/datasets/kaustubhb999/tomatoleaf)

### 5.1. Cấu hình Kaggle API

1. Vào Kaggle → Account → API → **Create New Token** → tải `kaggle.json`
2. Đặt file:

```bash
mkdir -p ~/.kaggle
cp ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

### 5.2. Tải và giải nén vào đúng đường dẫn

```bash
cd Tomato_Leaf_Disease_Classification
mkdir -p raw_dataset
kaggle datasets download -d kaustubhb999/tomatoleaf -p raw_dataset --unzip
```

Notebook training kỳ vọng ảnh tại:

```text
<PROJECT_ROOT>/raw_dataset/tomato/...
```

Nếu sau khi giải nén cấu trúc khác (ví dụ `raw_dataset/train/...`), tạo symlink hoặc di chuyển cho khớp:

```bash
# Ví dụ nếu dataset nằm trong raw_dataset/tomato/train/...
ls raw_dataset/
# Điều chỉnh DATASET_ROOT trong notebook cho đúng thư mục chứa ảnh theo manifest
```

Sau bước này, cell kiểm tra path phải in `DATASET_ROOT exists: True`.

---

## 6. Cấu hình notebook trước khi train

Mở **cả 3** notebook v1_3 và sửa **2 cell** sau.

### 6.1. Cell Run Configuration — đổi sang full

```python
RUN_MODE = "full"   # Đổi từ "smoke"
```

Giữ nguyên các tham số đã preregister:

```python
SEEDS = [42, 123, 2026]
BATCH_SIZE = 32
PATIENCE_EARLY_STOP = 10
PATIENCE_REDUCE_LR = 5
IMAGE_SIZE = (224, 224)
```

### 6.2. Cell Paths — trỏ về thư mục project trên máy GPU

Thay đường dẫn Colab/Drive bằng đường dẫn thật trên máy local:

```python
from pathlib import Path

PROJECT_ROOT = Path("/đường/dẫn/đầy/đủ/Tomato_Leaf_Disease_Classification")
CANONICAL_RUN_ID = "v3_1_1_20260626T064606Z"
MANIFEST_DIR = PROJECT_ROOT / "colab_artifacts/eda_runs" / CANONICAL_RUN_ID / "manifests"
DATASET_ROOT = PROJECT_ROOT / "raw_dataset" / "tomato"
```

Đổi `MODEL_OUTPUT_BASE` theo từng notebook:

| Notebook | `MODEL_OUTPUT_BASE` |
|---|---|
| `01_custom_cnn_v1_3.ipynb` | `PROJECT_ROOT / "colab_artifacts/custom_cnn"` |
| `02_mobilenetv2_v1_3.ipynb` | `PROJECT_ROOT / "colab_artifacts/mobilenetv2"` |
| `03_efficientnetb0_v1_3.ipynb` | `PROJECT_ROOT / "colab_artifacts/efficientnetb0"` |

### 6.3. Cell Colab-only — bỏ qua an toàn

- Cell `!pip install ...`: có thể chạy lại hoặc bỏ qua nếu đã cài từ `requirements_local_gpu.txt`
- Cell `drive.mount(...)`: sẽ in `Not on Colab — skipping Drive mount` — **bình thường**

---

## 7. Thứ tự chạy FULL (bắt buộc tuần tự)

Chạy **Run All** từng notebook, chờ xong hẳn mới sang notebook tiếp theo:

```text
Bước 1: 01_custom_cnn_v1_3.ipynb       RUN_MODE="full"  → 3 seed
Bước 2: 02_mobilenetv2_v1_3.ipynb      RUN_MODE="full"  → 3 seed
Bước 3: 03_efficientnetb0_v1_3.ipynb   RUN_MODE="full"  → 3 seed
```

**Tổng cộng:** 9 run độc lập (3 model × 3 seed).

### Thời gian ước tính (GPU consumer, ví dụ RTX 3060/4060)

| Model | Mỗi seed (ước tính) | 3 seeds |
|---|---|---|
| Custom CNN | 1–3 giờ | 3–9 giờ |
| MobileNetV2 (2 stage) | 2–4 giờ | 6–12 giờ |
| EfficientNetB0 (2 stage) | 3–6 giờ | 9–18 giờ |

Tổng có thể **18–40 giờ** tuỳ GPU. Có thể chạy qua đêm; không tắt máy giữa chừng một seed.

---

## 8. Full mode làm gì khác smoke?

Theo `TRAINING_PROTOCOL_v1.md` §15:

| | Smoke | Full |
|---|---|---|
| Dữ liệu train/val | Subset nhỏ (~200/50 ảnh) | Toàn bộ canonical manifest |
| Epoch | 2 | Tối đa 80 (CNN) / 30+30 (transfer) + early stopping |
| Báo cáo kết quả | **KHÔNG** | **CÓ** — đăng ký vào `RESULT_REGISTRY.md` |
| `run_mode` trong metadata | `smoke` | `full` |

Full mode **không được** dùng để tinh chỉnh hyperparameter sau khi đã nhìn test set. Test chỉ chạy **một lần** sau khi checkpoint đã chọn theo `val_loss`.

---

## 9. Kiểm tra sau mỗi seed / mỗi notebook

Mỗi run thành công tạo thư mục dạng:

```text
colab_artifacts/<model>/<model>_full_seed<SEED>_<timestamp>/
```

Checklist bắt buộc:

- [ ] `run_metadata.json` → `"status": "completed"`
- [ ] `run_log.txt` → kết thúc bằng `STATUS=COMPLETED`
- [ ] `config.json` → `"run_mode": "full"`, `"early_stopping_patience": 10`
- [ ] `environment.json` tồn tại
- [ ] `best_checkpoint/best_model.keras` tồn tại
- [ ] Transfer models: `checkpoint_selection.json`, `model_summary_stage1.txt`, `model_summary_finetune.txt`
- [ ] Metrics: `image_level_metrics.json`, `source_group_level_metrics.json`
- [ ] Terminal in: `COMPLETED: <RUN_ID>` (không có dòng `SMOKE — NOT FOR REPORTING`)

Sau khi xong cả 3 notebook, chạy kiểm tra local (không train):

```bash
.venv/bin/python scripts/validate_phase_3b3_pre_full_patch.py
```

---

## 10. Đưa kết quả về máy Mac

Artifact full **không** nên push lên GitHub (file `.keras` lớn, đã loại trong `.gitignore`).

### Cách 1 — Nén và copy qua mạng LAN / USB

```bash
cd Tomato_Leaf_Disease_Classification
tar -czf phase3b_full_artifacts_$(date -u +%Y%m%dT%H%M%SZ).tar.gz \
  colab_artifacts/custom_cnn \
  colab_artifacts/mobilenetv2 \
  colab_artifacts/efficientnetb0

# Trên máy Mac:
scp user@gpu-machine:/path/to/phase3b_full_artifacts_*.tar.gz .
tar -xzf phase3b_full_artifacts_*.tar.gz
```

### Cách 2 — Google Drive / cloud

Upload thư mục `colab_artifacts/{custom_cnn,mobilenetv2,efficientnetb0}` lên Drive, tải về Mac, giải nén vào đúng vị trí trong project.

Sau khi có artifact trên Mac, đăng ký vào `00_governance/RESULT_REGISTRY.md` trước khi dùng trong báo cáo.

---

## 11. Tham số đã khóa (không đổi khi full)

Theo `TRAINING_PROTOCOL_v1.md` — **không sửa** khi đã bắt đầu full:

- `SEEDS = [42, 123, 2026]`
- `BATCH_SIZE = 32`
- `PATIENCE_EARLY_STOP = 10`
- Không class weighting
- Augmentation đồng nhất 3 model
- Transfer: MobileNetV2 unfreeze 50 layer cuối; EfficientNetB0 unfreeze toàn backbone stage 2
- LR fine-tune: `1e-5`; stage 1: `1e-3`

---

## 12. Troubleshooting

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `GPUs: []` | TF không thấy CUDA | Cài lại `pip install "tensorflow[and-cuda]>=2.15"`; kiểm tra `nvidia-smi` |
| `MANIFEST_DIR exists: False` | Chưa clone đủ hoặc sai `PROJECT_ROOT` | Kiểm tra `colab_artifacts/eda_runs/v3_1_1_.../manifests/` |
| `DATASET_ROOT exists: False` | Dataset chưa tải / sai path | Chạy lại `kaggle datasets download`; chỉnh `DATASET_ROOT` |
| SHA256 manifest lỗi | Manifest bị sửa | Không sửa file manifest; clone lại từ GitHub |
| OOM (out of memory) | GPU VRAM không đủ | Giảm `BATCH_SIZE` **chỉ sau khi preregister** — hiện tại protocol khóa 32; thử đóng app khác hoặc GPU lớn hơn |
| `PATIENCE_EARLY_STOP` mismatch | Sai protocol | Đặt `PATIENCE_EARLY_STOP = 10` |
| Training rất chậm trên CPU | Không dùng GPU | Dừng; sửa môi trường GPU trước khi chạy full |
| `Incompatible capture_environment API` | `src/` cũ | `git pull` lấy `src/` mới nhất |

---

## 13. Tài liệu liên quan

- `documentation/COLAB_TRAINING_GUIDE_v1_3.md` — smoke test và tiêu chí PASS
- `00_governance/TRAINING_PROTOCOL_v1.md` — giao thức huấn luyện preregistered
- `00_governance/EVALUATION_PROTOCOL_v1.md` — đánh giá test
- `00_governance/CANONICAL_EDA_RUN.md` — manifest canonical
- `documentation/RESULT_IMPORT_GUIDE.md` — nhập artifact về project
