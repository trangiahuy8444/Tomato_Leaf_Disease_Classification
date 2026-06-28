"""config.py — Cấu hình tập trung cho dự án Tomato Leaf Disease Classification.

Mục đích: MỘT nơi duy nhất chứa đường dẫn, seed, tỉ lệ split, và các hằng số
dùng chung cho `notebooks/00_dataset_eda.ipynb` và các notebook 01-05 sau này
(Giai đoạn 3B). Người dùng chỉ cần sửa các biến trong khối "CẤU HÌNH NGƯỜI
DÙNG" — không cần sửa đường dẫn rải rác ở nhiều cell/nhiều file.

KHÔNG import TensorFlow/Keras ở đây — module này chỉ phục vụ việc tổ chức
dữ liệu (Giai đoạn 3A), chưa liên quan đến huấn luyện mô hình. Việc này giữ
cho `src/` có thể được import nhẹ (kiểm tra cú pháp/import) trên máy local
mà không cần tải TensorFlow hay dataset.

Xem 00_governance/DECISION_LOG.md để biết lý do của các lựa chọn mặc định
(SPLIT_SEED=42, TRAIN/VAL/TEST=70/15/15, SEEDS=[42, 123, 2026]).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

# =============================================================================
# CẤU HÌNH NGƯỜI DÙNG — chỉnh ở đây, KHÔNG chỉnh rải rác ở các cell khác
# =============================================================================

# True: dùng Google Drive để lưu trữ lâu dài artifact giữa các phiên Colab.
# False: chỉ dùng thư mục tạm /content/ (mất khi runtime bị thu hồi) — notebook
# sẽ tự cung cấp bước nén + tải ZIP về máy ở cuối, xem COLAB_RUN_GUIDE.md.
USE_GOOGLE_DRIVE: bool = True

# Thư mục gốc của dự án TRÊN COLAB khi USE_GOOGLE_DRIVE=True.
# Người dùng có thể đổi đường dẫn này nếu đặt dự án ở vị trí khác trong Drive,
# nhưng không cần đổi gì khác trong notebook.
PROJECT_ROOT_DRIVE: Path = Path(
    "/content/drive/MyDrive/Tomato_Leaf_Disease_Classification"
)

# Thư mục gốc tạm trên Colab khi USE_GOOGLE_DRIVE=False.
PROJECT_ROOT_LOCAL_RUNTIME: Path = Path(
    "/content/Tomato_Leaf_Disease_Classification"
)

# Kaggle dataset slug — dataset thật sẽ được tải qua Kaggle API trong notebook.
# Nguồn: https://www.kaggle.com/datasets/kaustubhb999/tomatoleaf
# (xem 00_governance/PROJECT_PLAN.md, Mục 1).
DATASET_SLUG: str = "kaustubhb999/tomatoleaf"

# Seed dùng riêng cho việc CHIA SPLIT (group-aware stratified 70/15/15).
# Tách riêng khỏi SEEDS (dùng cho huấn luyện mô hình ở Giai đoạn 3B) để việc
# tái lập split không phụ thuộc vào seed huấn luyện của từng mô hình.
SPLIT_SEED: int = 42

TRAIN_RATIO: float = 0.70
VAL_RATIO: float = 0.15
TEST_RATIO: float = 0.15

# 3 seed huấn luyện chính thức cho MỌI mô hình (Custom CNN, MobileNetV2,
# EfficientNetB0) ở Giai đoạn 3B — xem 00_governance/EXPERIMENT_RULES.md,
# Mục 4. KHÔNG đổi danh sách này sau khi đã có kết quả thật từ bất kỳ mô hình
# nào, trừ khi ghi quyết định thay đổi vào DECISION_LOG.md.
SEEDS: List[int] = [42, 123, 2026]

# --- Cấu hình phát hiện duplicate ảnh (xem src/data_utils.py) --------------

# Perceptual hash dùng để tìm near-duplicate candidate. Thuật toán: average
# hash (aHash) qua thư viện `imagehash` (ImageHash.average_hash), kích thước
# hash = PHASH_SIZE x PHASH_SIZE bit (mặc định 8x8 = 64 bit). Ngưỡng Hamming
# distance để coi là "candidate" near-duplicate: PHASH_HAMMING_THRESHOLD.
# Lý do chọn aHash thay vì pHash (DCT-based): aHash rẻ hơn về tính toán, đủ
# nhạy để bắt ảnh gần trùng do chụp liên tiếp/crop nhẹ — ĐÁNH ĐỔI: aHash kém
# bền hơn pHash với thay đổi độ sáng/contrast mạnh → có thể bỏ sót một số cặp
# near-duplicate thật (false negative). Xem chi tiết & giới hạn trong
# notebook (Bước 10) và `near_duplicate_candidates()` trong data_utils.py.
PHASH_SIZE: int = 8
PHASH_HAMMING_THRESHOLD: int = 5

# Số băng (bands) dùng cho kỹ thuật LSH-banding để tránh so sánh O(N^2) khi
# tìm near-duplicate trên dataset lớn. Hash 64-bit được chia thành
# PHASH_NUM_BANDS băng bằng nhau; hai ảnh chỉ được so sánh Hamming distance
# đầy đủ nếu trùng nhau ở ÍT NHẤT một băng. Xem data_utils.near_duplicate_candidates.
PHASH_NUM_BANDS: int = 4

# Nếu số cặp candidate sau banding vẫn vượt ngưỡng này, notebook sẽ lấy mẫu
# đại diện (random, seed=SPLIT_SEED) thay vì xử lý toàn bộ, và ghi rõ giới hạn
# vào near_duplicate_candidates.csv (xem cột `sampled`).
MAX_NEAR_DUP_PAIRS_TO_REPORT: int = 5000

# --- Đường dẫn output tương đối với PROJECT_ROOT (áp dụng cho cả Drive và
# runtime tạm) — KHÔNG đổi tên các thư mục này, vì 00_governance/
# ARTIFACT_SCHEMA.md và notebook 01-05 (Giai đoạn 3B) sẽ tham chiếu trực tiếp.
MANIFEST_DIRNAME: str = "colab_artifacts/manifests"
EDA_ARTIFACT_DIRNAME: str = "colab_artifacts/manifests/eda_artifacts"

# --- Bổ sung v3 (2026-06-22) — sửa source-lineage leakage (audit FAIL) -----
# Xem 00_governance/DECISION_LOG.md, mục "Audit độc lập manifest v2 →
# INVALID_FOR_TRAINING". KHÔNG đổi các hằng số v2 phía trên (PHASH_SIZE,
# PHASH_HAMMING_THRESHOLD, PHASH_NUM_BANDS, MAX_NEAR_DUP_PAIRS_TO_REPORT) —
# v3 tái dùng đúng các giá trị đó cho near_duplicate_candidates_v3(), chỉ đổi
# CỘT hash đầu vào (Sec 7) và phạm vi so sánh (chỉ trong cùng lớp).

# Sec 7 — near_duplicate_candidates_v3() ưu tiên dHash (difference hash) hơn
# aHash, vì dHash bền hơn với thay đổi sáng/contrast (lý do kỹ thuật, xem
# docstring near_duplicate_candidates_v3 trong src/data_utils.py). Đổi giá
# trị này nếu muốn dùng pHash (DCT-based) một khi hàm tính pHash được thêm.
NEAR_DUP_HASH_COLUMN_V3: str = "perceptual_hash_dhash"

# Sec 8 — ngưỡng cảnh báo "tỉ lệ nguồn độc lập / số ảnh" thấp bất thường theo
# lớp trong build_source_group_class_comparison_table(). Ngưỡng kỹ thuật tự
# đặt TRƯỚC khi xem số liệu thật của từng lớp (cùng tinh thần với ngưỡng 5%
# label-conflict đã ghi ở DECISION_LOG.md) — không hồi chỉnh sau khi thấy số
# liệu để tránh thiên lệch xác nhận (confirmation bias).
LOW_INDEPENDENT_SOURCE_RATIO_THRESHOLD: float = 0.5

# Tên file artifact MỚI của v3 (Sec 3-8), ghi vào cùng EDA_ARTIFACT_DIRNAME ở
# trên — KHÔNG tạo thư mục mới, chỉ thêm file. Liệt kê tập trung ở đây để
# notebook và mọi script kiểm tra cục bộ dùng đúng MỘT nguồn tên file, tránh
# gõ nhầm tên rải rác trong nhiều cell.
EDA_ARTIFACT_FILENAMES_V3: dict = {
    "dataset_tree_summary": "dataset_tree_summary.json",
    "dataset_partition_summary": "dataset_partition_summary.csv",
    "source_lineage_report": "source_lineage_report.csv",
    "source_group_summary": "source_group_summary.json",
    "source_group_parse_failures": "source_group_parse_failures.csv",
    "source_group_cross_partition_report": "source_group_cross_partition_report.csv",
    "exact_duplicate_selection_report": "exact_duplicate_selection_report.csv",
    "source_group_split_validation": "source_group_split_validation.json",
    "source_group_distribution_by_split": "source_group_distribution_by_split.csv",
    "source_group_class_comparison_table": "source_group_class_comparison_table.csv",
    "near_duplicate_candidates_v3": "near_duplicate_candidates_v3.csv",
    "near_duplicate_contact_sheet_v3": "near_duplicate_contact_sheet_v3.png",
    "source_lineage_contact_sheet": "source_lineage_contact_sheet.png",
}


@dataclass
class ProjectConfig:
    """Gói toàn bộ cấu hình thành một đối tượng duy nhất để notebook import
    và dùng nhất quán (`from src.config import get_config`)."""

    use_google_drive: bool = USE_GOOGLE_DRIVE
    project_root: Path = field(default_factory=lambda: Path("."))
    dataset_slug: str = DATASET_SLUG
    split_seed: int = SPLIT_SEED
    train_ratio: float = TRAIN_RATIO
    val_ratio: float = VAL_RATIO
    test_ratio: float = TEST_RATIO
    seeds: List[int] = field(default_factory=lambda: list(SEEDS))
    phash_size: int = PHASH_SIZE
    phash_hamming_threshold: int = PHASH_HAMMING_THRESHOLD
    phash_num_bands: int = PHASH_NUM_BANDS
    max_near_dup_pairs_to_report: int = MAX_NEAR_DUP_PAIRS_TO_REPORT

    @property
    def manifest_dir(self) -> Path:
        return self.project_root / MANIFEST_DIRNAME

    @property
    def eda_artifact_dir(self) -> Path:
        return self.project_root / EDA_ARTIFACT_DIRNAME

    def validate(self) -> None:
        """Kiểm tra cấu hình hợp lệ trước khi notebook chạy bất kỳ bước nào."""
        total = self.train_ratio + self.val_ratio + self.test_ratio
        if abs(total - 1.0) > 1e-6:
            raise ValueError(
                f"TRAIN_RATIO + VAL_RATIO + TEST_RATIO phải bằng 1.0, "
                f"hiện tại = {total}"
            )
        if len(self.seeds) != 3:
            raise ValueError(
                f"EXPERIMENT_RULES.md yêu cầu đúng 3 seed huấn luyện, "
                f"hiện tại có {len(self.seeds)}: {self.seeds}"
            )


def get_config(use_google_drive: Optional[bool] = None) -> ProjectConfig:
    """Tạo ProjectConfig, tự xác định project_root theo USE_GOOGLE_DRIVE.

    Gọi hàm này ngay sau cell mount Drive (nếu có) trong notebook 00.
    `use_google_drive=None` (mặc định) dùng giá trị module-level USE_GOOGLE_DRIVE
    ở trên; truyền tham số tường minh nếu muốn override trong một phiên chạy
    cụ thể (ví dụ debug nhanh không cần Drive).
    """
    use_drive = USE_GOOGLE_DRIVE if use_google_drive is None else use_google_drive
    root = PROJECT_ROOT_DRIVE if use_drive else PROJECT_ROOT_LOCAL_RUNTIME
    cfg = ProjectConfig(use_google_drive=use_drive, project_root=root)
    cfg.validate()
    return cfg


def ensure_output_dirs(cfg: ProjectConfig) -> None:
    """Tạo các thư mục output cần thiết nếu chưa tồn tại. An toàn khi gọi
    nhiều lần (idempotent) — không xóa hoặc ghi đè artifact đã có."""
    cfg.manifest_dir.mkdir(parents=True, exist_ok=True)
    cfg.eda_artifact_dir.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    # Kiểm tra cú pháp/sanity nhẹ — KHÔNG mount Drive, KHÔNG tải dataset.
    cfg = get_config(use_google_drive=False)
    print("Config hợp lệ. project_root =", cfg.project_root)
    print("seeds =", cfg.seeds, "| split_seed =", cfg.split_seed)
