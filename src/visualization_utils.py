"""visualization_utils.py — Vẽ biểu đồ/ảnh minh hoạ cho `00_dataset_eda.ipynb`.

Mọi hàm ở đây chỉ vẽ dữ liệu được truyền vào (DataFrame/dict đã tính sẵn từ
`src/data_utils.py`) — KHÔNG tự đọc dataset, KHÔNG tự tính lại số liệu. Tách
riêng khỏi data_utils.py để có thể import nhẹ (kiểm tra cú pháp) mà không cần
matplotlib nếu chỉ muốn test logic dữ liệu, và ngược lại.

Phụ thuộc: matplotlib, Pillow (PIL), numpy, pandas.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd


def plot_class_distribution(
    df: pd.DataFrame,
    class_column: str,
    title: str,
    output_path: Path,
    figsize=(10, 6),
) -> None:
    """Vẽ bar chart số lượng ảnh theo lớp từ một DataFrame thật (inventory
    hoặc một manifest split cụ thể). Lưu PNG, không hiển thị tương tác (an
    toàn khi chạy non-interactive trên Colab `Run all`)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    counts = df[class_column].value_counts().sort_index()

    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(counts.index.astype(str), counts.values, color="#4C78A8")
    ax.set_title(title)
    ax.set_xlabel("Lớp (class_name)")
    ax.set_ylabel("Số lượng ảnh")
    ax.tick_params(axis="x", rotation=45)
    for i, v in enumerate(counts.values):
        ax.text(i, v, str(v), ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_split_class_distribution(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    output_path: Path,
    figsize=(12, 7),
) -> None:
    """Vẽ grouped bar chart so sánh số lượng ảnh mỗi lớp giữa train/val/test
    — dùng để kiểm tra trực quan tỉ lệ phân lớp có được giữ tương đối đều
    qua 3 split hay không (group-aware split không đảm bảo tuyệt đối)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    all_classes = sorted(
        set(train_df["class_name"]) | set(val_df["class_name"]) | set(test_df["class_name"])
    )
    train_counts = train_df["class_name"].value_counts().reindex(all_classes, fill_value=0)
    val_counts = val_df["class_name"].value_counts().reindex(all_classes, fill_value=0)
    test_counts = test_df["class_name"].value_counts().reindex(all_classes, fill_value=0)

    x = np.arange(len(all_classes))
    width = 0.27

    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(x - width, train_counts.values, width, label="train", color="#4C78A8")
    ax.bar(x, val_counts.values, width, label="val", color="#F58518")
    ax.bar(x + width, test_counts.values, width, label="test", color="#54A24B")
    ax.set_xticks(x)
    ax.set_xticklabels(all_classes, rotation=45, ha="right")
    ax.set_ylabel("Số lượng ảnh")
    ax.set_title("Phân bố lớp theo split (train/val/test) — dữ liệu thật")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_image_size_distribution(
    df: pd.DataFrame,
    output_path: Path,
    figsize=(10, 6),
) -> None:
    """Scatter width x height cho ảnh decode_status == 'ok'. Nếu mọi ảnh
    cùng kích thước (phổ biến với dataset đã chuẩn hoá), biểu đồ sẽ chỉ có
    một điểm — đây là kết quả thật, không phải lỗi vẽ."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    valid = df[df["decode_status"] == "ok"]
    fig, ax = plt.subplots(figsize=figsize)
    ax.scatter(valid["width"], valid["height"], alpha=0.3, s=10, color="#4C78A8")
    ax.set_xlabel("Width (px)")
    ax.set_ylabel("Height (px)")
    ax.set_title(f"Phân bố kích thước ảnh thật (n={len(valid)})")
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_sample_images(
    df: pd.DataFrame,
    dataset_root: Path,
    output_path: Path,
    samples_per_class: int = 3,
    seed: int = 42,
    figsize_per_cell=(2.2, 2.2),
) -> None:
    """Lưới ảnh mẫu thật, lấy ngẫu nhiên (seed cố định) `samples_per_class`
    ảnh decode_status=='ok' mỗi lớp, ghép thành contact sheet PNG. Nếu một
    lớp có ít hơn samples_per_class ảnh hợp lệ, lấy hết số ảnh có — không
    raise lỗi, không lặp ảnh để "đủ số".
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    dataset_root = Path(dataset_root)
    valid = df[df["decode_status"] == "ok"]
    classes = sorted(valid["class_name"].unique())

    rng = np.random.RandomState(seed)
    selections: Dict[str, List[str]] = {}
    for cls in classes:
        rows = valid[valid["class_name"] == cls]
        n = min(samples_per_class, len(rows))
        chosen = rows.sample(n=n, random_state=rng.randint(0, 2**31 - 1))
        selections[cls] = chosen["relative_path"].tolist()

    n_rows = len(classes)
    n_cols = samples_per_class
    fig, axes = plt.subplots(
        n_rows,
        n_cols,
        figsize=(figsize_per_cell[0] * n_cols, figsize_per_cell[1] * n_rows),
        squeeze=False,
    )
    for r, cls in enumerate(classes):
        paths = selections[cls]
        for c in range(n_cols):
            ax = axes[r][c]
            ax.axis("off")
            if c < len(paths):
                img_path = dataset_root / paths[c]
                try:
                    with Image.open(img_path) as img:
                        ax.imshow(img.convert("RGB"))
                except Exception as exc:  # noqa: BLE001
                    ax.text(0.5, 0.5, f"Lỗi mở ảnh:\n{type(exc).__name__}", ha="center", va="center")
            if c == 0:
                ax.set_ylabel(cls, fontsize=8)
                ax.axis("on")
                ax.set_xticks([])
                ax.set_yticks([])
    fig.suptitle("Ảnh mẫu thật theo lớp (lấy ngẫu nhiên, seed cố định)")
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_near_duplicate_contact_sheet(
    candidates_df: pd.DataFrame,
    dataset_root: Path,
    output_path: Path,
    max_pairs_to_show: int = 12,
    seed: int = 42,
) -> None:
    """Vẽ contact sheet các cặp near-duplicate candidate thật (ảnh A | ảnh B
    cạnh nhau), để người dùng xem xét trực quan. Nếu không có candidate nào,
    vẫn tạo một PNG ghi rõ "Không có near-duplicate candidate nào được tìm
    thấy" — không bỏ qua việc xuất file (notebook luôn xuất đủ artifact)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    dataset_root = Path(dataset_root)

    if candidates_df.empty:
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.axis("off")
        ax.text(
            0.5,
            0.5,
            "Không có near-duplicate candidate nào được tìm thấy "
            "với ngưỡng/cấu hình hiện tại.",
            ha="center",
            va="center",
            wrap=True,
        )
        fig.savefig(output_path, dpi=150)
        plt.close(fig)
        return

    n_show = min(max_pairs_to_show, len(candidates_df))
    sample = candidates_df.sample(n=n_show, random_state=seed)

    fig, axes = plt.subplots(n_show, 2, figsize=(4.4, 2.2 * n_show), squeeze=False)
    for i, (_, row) in enumerate(sample.iterrows()):
        for j, col in enumerate(["relative_path_a", "relative_path_b"]):
            ax = axes[i][j]
            ax.axis("off")
            img_path = dataset_root / row[col]
            try:
                with Image.open(img_path) as img:
                    ax.imshow(img.convert("RGB"))
            except Exception as exc:  # noqa: BLE001
                ax.text(0.5, 0.5, f"Lỗi mở ảnh:\n{type(exc).__name__}", ha="center", va="center")
        axes[i][0].set_title(f"A (hamming={row['hamming_distance']})", fontsize=8)
        axes[i][1].set_title("B", fontsize=8)

    fig.suptitle(f"Near-duplicate candidates (hiển thị {n_show}/{len(candidates_df)})")
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


# =============================================================================
# === BỔ SUNG v3 (2026-06-22) — Sec 7/8: contact sheet đầy đủ nhãn lineage ===
# =============================================================================


def plot_near_duplicate_contact_sheet_v3(
    candidates_df: pd.DataFrame,
    dataset_root: Path,
    output_path: Path,
    max_pairs_to_show: int = 12,
    seed: int = 42,
) -> None:
    """Sec 7 — bản v3 của `plot_near_duplicate_contact_sheet()`: mỗi cặp
    hiển thị ĐẦY ĐỦ filename, class, source partition, source_group_id, và
    (nếu cột `split_a`/`split_b` có mặt — sau khi gọi
    `data_utils.enrich_near_duplicate_candidates_with_split()`) cả split đã
    chia — để người xem tự đánh giá xem cặp near-duplicate có đáng lo (ví dụ
    KHÁC source_group_id nhưng lại CÙNG split, hay khác split hẳn) hay chỉ là
    biến thể đã được gộp đúng vào cùng source_group/cùng split rồi (không
    còn là rủi ro leakage, chỉ là ảnh giống nhau một cách lành tính).

    Giống bản v2: nếu không có candidate nào, vẫn xuất 1 PNG ghi rõ lý do —
    không bỏ qua việc tạo file."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    dataset_root = Path(dataset_root)
    has_split_cols = "split_a" in candidates_df.columns and "split_b" in candidates_df.columns

    if candidates_df.empty:
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.axis("off")
        ax.text(
            0.5,
            0.5,
            "Không có near-duplicate candidate nào được tìm thấy (v3 — chỉ "
            "so sánh ảnh cùng lớp, không bắc cầu) với ngưỡng/cấu hình hiện tại.",
            ha="center",
            va="center",
            wrap=True,
        )
        fig.savefig(output_path, dpi=150)
        plt.close(fig)
        return

    n_show = min(max_pairs_to_show, len(candidates_df))
    sample = candidates_df.sample(n=n_show, random_state=seed)

    fig, axes = plt.subplots(n_show, 2, figsize=(5.6, 2.8 * n_show), squeeze=False)
    for i, (_, row) in enumerate(sample.iterrows()):
        for j, side in enumerate(["a", "b"]):
            ax = axes[i][j]
            ax.axis("off")
            rel_path = row[f"relative_path_{side}"]
            img_path = dataset_root / rel_path
            try:
                with Image.open(img_path) as img:
                    ax.imshow(img.convert("RGB"))
            except Exception as exc:  # noqa: BLE001
                ax.text(0.5, 0.5, f"Lỗi mở ảnh:\n{type(exc).__name__}", ha="center", va="center")
            label_lines = [
                Path(rel_path).name,
                f"class={row[f'class_name_{side}']}",
                f"partition={row.get(f'source_partition_{side}')}",
                f"source_group={row.get(f'source_group_id_{side}')}",
            ]
            if has_split_cols:
                label_lines.append(f"split={row.get(f'split_{side}')}")
            ax.set_title("\n".join(label_lines), fontsize=6, loc="left")
        axes[i][0].set_ylabel(f"hamming={row['hamming_distance']}", fontsize=7)

    fig.suptitle(
        f"Near-duplicate candidates v3 — CHỈ chẩn đoán, KHÔNG dùng để ràng buộc "
        f"split (hiển thị {n_show}/{len(candidates_df)})"
    )
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_source_lineage_contact_sheet(
    lineage_report_df: pd.DataFrame,
    dataset_root: Path,
    output_path: Path,
    max_groups_to_show: int = 8,
    max_images_per_group: int = 4,
    seed: int = 42,
) -> None:
    """Sec 4 — contact sheet minh hoạ trực quan các `source_group_id` có
    nhiều ảnh (biến thể augmentation của cùng một ảnh gốc) — mỗi dòng là một
    source_group_id, các cột là từng ảnh thành viên (basename + partition
    gốc), giúp người xem TỰ MẮT xác nhận các ảnh trong cùng một dòng thật sự
    trông giống nhau (cùng nguồn) trước khi tin vào logic parse filename.

    Ưu tiên hiển thị các group có `crosses_source_partition == True` trước
    (đây là các group minh chứng trực tiếp cho Lỗi A — rủi ro source-lineage
    leakage nếu không gộp theo source_group_id khi chia split). Nếu không có
    group nào (`lineage_report_df` rỗng), vẫn xuất 1 PNG ghi rõ lý do."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    dataset_root = Path(dataset_root)

    if lineage_report_df.empty:
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.axis("off")
        ax.text(
            0.5,
            0.5,
            "Không có source_group_id nào có >1 ảnh — không có gì để minh "
            "hoạ lineage.",
            ha="center",
            va="center",
            wrap=True,
        )
        fig.savefig(output_path, dpi=150)
        plt.close(fig)
        return

    ordered = lineage_report_df.sort_values(
        "crosses_source_partition", ascending=False
    )
    n_groups = min(max_groups_to_show, len(ordered))
    rng = np.random.RandomState(seed)
    chosen_groups = ordered.iloc[:n_groups]

    fig, axes = plt.subplots(
        n_groups,
        max_images_per_group,
        figsize=(2.4 * max_images_per_group, 2.6 * n_groups),
        squeeze=False,
    )
    for r, (_, group_row) in enumerate(chosen_groups.iterrows()):
        members = group_row["relative_paths"].split(";")
        n_show = min(max_images_per_group, len(members))
        shown = rng.choice(members, size=n_show, replace=False) if len(members) > n_show else members[:n_show]
        for c in range(max_images_per_group):
            ax = axes[r][c]
            ax.axis("off")
            if c < len(shown):
                rel_path = shown[c]
                img_path = dataset_root / rel_path
                try:
                    with Image.open(img_path) as img:
                        ax.imshow(img.convert("RGB"))
                except Exception as exc:  # noqa: BLE001
                    ax.text(0.5, 0.5, f"Lỗi mở ảnh:\n{type(exc).__name__}", ha="center", va="center")
                ax.set_title(Path(rel_path).name, fontsize=6)
            if c == 0:
                crosses = group_row["crosses_source_partition"]
                ax.set_ylabel(
                    f"{group_row['source_group_id']}\n"
                    f"({'BẮT CHÉO partition gốc' if crosses else 'cùng partition gốc'})",
                    fontsize=7,
                )
                ax.axis("on")
                ax.set_xticks([])
                ax.set_yticks([])
    fig.suptitle(
        f"Source-lineage contact sheet (Sec 4) — minh hoạ {n_groups} "
        f"source_group_id có nhiều ảnh nhất, ưu tiên group bắt chéo partition gốc"
    )
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
