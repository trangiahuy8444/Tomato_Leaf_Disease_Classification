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


def _short_class_display_name(class_name: str) -> str:
    """Rút gọn tên lớp Kaggle cho nhãn trục trên slide 16:9."""
    mapping = {
        "Tomato___Bacterial_spot": "Bacterial spot",
        "Tomato___Early_blight": "Early blight",
        "Tomato___Late_blight": "Late blight",
        "Tomato___Leaf_Mold": "Leaf mold",
        "Tomato___Septoria_leaf_spot": "Septoria",
        "Tomato___Spider_mites Two-spotted_spider_mite": "Spider mites",
        "Tomato___Target_Spot": "Target spot",
        "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "TYLCV",
        "Tomato___Tomato_mosaic_virus": "Mosaic virus",
        "Tomato___healthy": "Healthy",
    }
    return mapping.get(class_name, class_name.replace("Tomato___", ""))


def plot_class_distribution(
    df: pd.DataFrame,
    class_column: str,
    title: str,
    output_path: Path,
    figsize=(10, 6),
    presentation_mode: bool = False,
) -> None:
    """Vẽ bar chart số lượng ảnh theo lớp từ một DataFrame thật (inventory
    hoặc một manifest split cụ thể). Lưu PNG, không hiển thị tương tác (an
    toàn khi chạy non-interactive trên Colab `Run all`)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    counts = df[class_column].value_counts().sort_index()
    labels = [_short_class_display_name(str(c)) for c in counts.index]

    if presentation_mode:
        figsize = (14, 5.5)
        fig, ax = plt.subplots(figsize=figsize)
        y_pos = np.arange(len(labels))
        ax.barh(y_pos, counts.values, color="#4C78A8", height=0.72)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=10)
        ax.invert_yaxis()
        ax.set_xlabel("Số lượng ảnh", fontsize=11)
        for i, v in enumerate(counts.values):
            ax.text(v + max(counts.values) * 0.01, i, str(v), va="center", fontsize=9)
    else:
        fig, ax = plt.subplots(figsize=figsize)
        ax.bar(labels, counts.values, color="#4C78A8")
        ax.set_xlabel("Lớp")
        ax.set_ylabel("Số lượng ảnh")
        ax.tick_params(axis="x", rotation=45)
        for i, v in enumerate(counts.values):
            ax.text(i, v, str(v), ha="center", va="bottom", fontsize=8)

    ax.set_title(title, fontsize=12 if presentation_mode else None)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, facecolor="white")
    plt.close(fig)


def plot_split_class_distribution(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    output_path: Path,
    figsize=(12, 7),
    presentation_mode: bool = False,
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

    short_labels = [_short_class_display_name(c) for c in all_classes]
    x = np.arange(len(all_classes))
    width = 0.27

    if presentation_mode:
        figsize = (14, 5.8)
    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(x - width, train_counts.values, width, label="Train", color="#4C78A8")
    ax.bar(x, val_counts.values, width, label="Val", color="#F58518")
    ax.bar(x + width, test_counts.values, width, label="Test", color="#54A24B")
    ax.set_xticks(x)
    if presentation_mode:
        ax.set_xticklabels(short_labels, rotation=0, ha="center", fontsize=9)
    else:
        ax.set_xticklabels(all_classes, rotation=45, ha="right")
    ax.set_ylabel("Số lượng ảnh", fontsize=11)
    ax.set_title(
        "Phân bố lớp theo train / val / test",
        fontsize=12,
    )
    ax.legend(fontsize=10)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, facecolor="white")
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


def split_sample_images_contact_sheet(
    source_path: Path,
    part1_path: Path,
    part2_path: Path,
    n_rows: int = 10,
    part1_count: int = 5,
) -> None:
    """Tách contact sheet dọc (mặc định 10 hàng × 3 cột) thành 2 PNG ngang.

    Mỗi hàng gốc (tên lớp + 3 ảnh) trở thành một dải ngang; part1 lấy
  `part1_count` hàng đầu, part2 lấy phần còn lại — phù hợp slide 16:9.
    """
    from PIL import Image

    source_path = Path(source_path)
    part1_path = Path(part1_path)
    part2_path = Path(part2_path)
    part1_path.parent.mkdir(parents=True, exist_ok=True)
    part2_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(source_path) as im:
        im = im.convert("RGBA")
        w, h = im.size
        row_h = h // n_rows
        strips = [
            im.crop((0, i * row_h, w, (i + 1) * row_h if i < n_rows - 1 else h))
            for i in range(n_rows)
        ]

    def save_part(strips_subset: Sequence[Image.Image], output_path: Path) -> None:
        canvas_h = row_h * len(strips_subset)
        canvas = Image.new("RGBA", (w, canvas_h), (255, 255, 255, 255))
        for i, strip in enumerate(strips_subset):
            canvas.paste(strip, (0, i * row_h))
        bg = Image.new("RGB", canvas.size, (255, 255, 255))
        bg.paste(canvas, mask=canvas.split()[3])
        bg.save(output_path, optimize=True)

    save_part(strips[:part1_count], part1_path)
    save_part(strips[part1_count:], part2_path)


def plot_sample_images_horizontal_parts(
    df: pd.DataFrame,
    dataset_root: Path,
    part1_path: Path,
    part2_path: Path,
    samples_per_class: int = 3,
    seed: int = 42,
    figsize_per_row: float = 1.65,
    label_col_ratio: float = 0.28,
) -> None:
    """Vẽ 2 PNG ngang cho slide: mỗi file 5 lớp, mỗi hàng = tên lớp + 3 ảnh mẫu."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    dataset_root = Path(dataset_root)
    part1_path = Path(part1_path)
    part2_path = Path(part2_path)
    part1_path.parent.mkdir(parents=True, exist_ok=True)

    valid = df[df["decode_status"] == "ok"]
    classes = sorted(valid["class_name"].unique())
    if len(classes) != 10:
        raise ValueError(f"Cần đúng 10 lớp, nhận được {len(classes)}.")

    rng = np.random.RandomState(seed)
    selections: Dict[str, List[str]] = {}
    for cls in classes:
        rows = valid[valid["class_name"] == cls]
        n = min(samples_per_class, len(rows))
        chosen = rows.sample(n=n, random_state=rng.randint(0, 2**31 - 1))
        selections[cls] = chosen["relative_path"].tolist()

    def render_part(class_subset: Sequence[str], output_path: Path) -> None:
        n_rows = len(class_subset)
        fig_w = 12.0
        fig_h = figsize_per_row * n_rows
        width_ratios = [label_col_ratio] + [1.0] * samples_per_class
        fig, axes = plt.subplots(
            n_rows,
            samples_per_class + 1,
            figsize=(fig_w, fig_h),
            squeeze=False,
            gridspec_kw={"width_ratios": width_ratios, "wspace": 0.05, "hspace": 0.08},
        )
        for r, cls in enumerate(class_subset):
            label_ax = axes[r][0]
            label_ax.axis("off")
            label_ax.text(
                1.0,
                0.5,
                cls,
                ha="right",
                va="center",
                fontsize=8,
                wrap=True,
            )
            paths = selections[cls]
            for c in range(samples_per_class):
                ax = axes[r][c + 1]
                ax.axis("off")
                if c < len(paths):
                    img_path = dataset_root / paths[c]
                    try:
                        with Image.open(img_path) as img:
                            ax.imshow(img.convert("RGB"))
                    except Exception as exc:  # noqa: BLE001
                        ax.text(
                            0.5,
                            0.5,
                            f"Lỗi mở ảnh:\n{type(exc).__name__}",
                            ha="center",
                            va="center",
                            fontsize=7,
                        )
        fig.subplots_adjust(left=0.02, right=0.99, top=0.98, bottom=0.02)
        fig.savefig(output_path, dpi=150, facecolor="white")
        plt.close(fig)

    render_part(classes[:5], part1_path)
    render_part(classes[5:], part2_path)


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


def plot_problem_statement_pipeline(
    dataset_root: Path,
    manifest_csv: Path,
    output_path: Path,
    seed: int = 42,
    figsize=(14, 4.2),
) -> None:
    """Minh hoạ luồng bài toán: ảnh lá → đặc trưng thị giác → nhãn lớp."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, Rectangle
    from PIL import Image

    dataset_root = Path(dataset_root)
    manifest_csv = Path(manifest_csv)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(manifest_csv)
    valid = df[df["decode_status"] == "ok"]
    rng = np.random.RandomState(seed)

    showcase = {
        "input": "Tomato___Early_blight",
        "spot": "Tomato___Bacterial_spot",
        "yellow": "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
        "healthy": "Tomato___healthy",
    }
    label_vi = {
        "Tomato___Early_blight": "Early blight\n(đốm nâu)",
    }

    def pick_image(class_name: str) -> np.ndarray:
        rows = valid[valid["class_name"] == class_name]
        if rows.empty:
            raise FileNotFoundError(f"Không có ảnh cho lớp {class_name} trong manifest.")
        rel = rows.sample(n=1, random_state=rng.randint(0, 2**31 - 1)).iloc[0]["relative_path"]
        with Image.open(dataset_root / rel) as img:
            return np.asarray(img.convert("RGB"))

    input_img = pick_image(showcase["input"])
    spot_img = pick_image(showcase["spot"])
    yellow_img = pick_image(showcase["yellow"])
    healthy_img = pick_image(showcase["healthy"])

    _render_problem_statement_figure(
        input_img,
        spot_img,
        yellow_img,
        healthy_img,
        label_vi[showcase["input"]],
        output_path,
        figsize,
        suptitle="Luồng xử lý: ảnh lá → đặc trưng → phân loại",
    )


def plot_problem_statement_from_contact_sheet(
    part1_path: Path,
    part2_path: Path,
    output_path: Path,
    figsize=(14, 4.2),
) -> None:
    """Fallback: cắt ô từ sample_images_part1/2.png khi không có raw dataset."""
    from PIL import Image

    part1_path = Path(part1_path)
    part2_path = Path(part2_path)
    output_path = Path(output_path)

    label_col_ratio = 0.28
    samples_per_class = 3
    n_rows = 5
    total_w_ratio = label_col_ratio + samples_per_class
    title_frac = 0.10  # suptitle "Ảnh mẫu thật theo lớp..."

    def crop_cell(sheet: Image.Image, row: int, img_col: int) -> np.ndarray:
        """img_col: 0..2 (cột ảnh, bỏ cột nhãn lớp bên trái)."""
        w, h = sheet.size
        title_h = int(h * title_frac)
        grid_h = h - title_h
        cell_h = grid_h // n_rows
        label_w = int(w * label_col_ratio / total_w_ratio)
        img_w = int(w * 1.0 / total_w_ratio)
        left = label_w + img_col * img_w
        upper = title_h + row * cell_h
        box = (left, upper, left + img_w, title_h + (row + 1) * cell_h)
        cell = sheet.crop(box)
        cw, ch = cell.size
        margin = int(min(cw, ch) * 0.04)
        cell = cell.crop((margin, margin, cw - margin, ch - margin))
        return np.asarray(cell.convert("RGB"))

    with Image.open(part1_path) as im1, Image.open(part2_path) as im2:
        # part1 rows 0..4 = 5 lớp đầu (alphabet): Bacterial_spot, Early_blight, ...
        input_img = crop_cell(im1, 1, 1)   # Early blight, ảnh giữa
        spot_img = crop_cell(im1, 0, 1)    # Bacterial spot
        # part2: TYLCV ~ row 2, healthy ~ row 4 (alphabet thứ tự lớp 6..10)
        yellow_img = crop_cell(im2, 2, 1)
        healthy_img = crop_cell(im2, 4, 1)

    _render_problem_statement_figure(
        input_img,
        spot_img,
        yellow_img,
        healthy_img,
        "Early blight\n(đốm nâu)",
        output_path,
        figsize,
        suptitle="Luồng xử lý: ảnh lá → đặc trưng → phân loại (ảnh mẫu dataset)",
    )


def _render_problem_statement_figure(
    input_img: np.ndarray,
    spot_img: np.ndarray,
    yellow_img: np.ndarray,
    healthy_img: np.ndarray,
    output_label: str,
    output_path: Path,
    figsize: Sequence[float],
    suptitle: str,
) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, Rectangle

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig = plt.figure(figsize=figsize, facecolor="white", layout="constrained")
    gs = fig.add_gridspec(1, 5, width_ratios=[1.15, 0.25, 1.35, 0.25, 0.95], wspace=0.08)

    ax_in = fig.add_subplot(gs[0, 0])
    ax_in.imshow(input_img)
    ax_in.axis("off")
    ax_in.set_title("Ảnh đầu vào\n(lá cà chua RGB)", fontsize=11, color="#124874", pad=8)

    ax_feat = fig.add_subplot(gs[0, 2])
    ax_feat.axis("off")
    ax_feat.set_title("Trích xuất đặc trưng thị giác", fontsize=11, color="#124874", pad=8)
    sub_gs = ax_feat.get_subplotspec().subgridspec(1, 3, wspace=0.06)
    for i, (img, title) in enumerate(
        zip([spot_img, yellow_img, healthy_img], ["Đốm / vết bệnh", "Vàng, cuốn lá", "Lá khỏe"])
    ):
        sub = fig.add_subplot(sub_gs[i])
        sub.imshow(img)
        sub.axis("off")
        sub.set_title(title, fontsize=9)

    ax_out = fig.add_subplot(gs[0, 4])
    ax_out.axis("off")
    ax_out.set_xlim(0, 1)
    ax_out.set_ylim(0, 1)
    ax_out.add_patch(Rectangle((0.05, 0.2), 0.9, 0.6, facecolor="#124874", edgecolor="none", alpha=0.12))
    ax_out.text(
        0.5,
        0.5,
        f"Phân lớp\n→\n{output_label}",
        ha="center",
        va="center",
        fontsize=12,
        fontweight="bold",
        color="#124874",
    )
    ax_out.set_title("Nhãn đầu ra", fontsize=11, color="#124874", pad=8)

    for col in (1, 3):
        ax_arrow = fig.add_subplot(gs[0, col])
        ax_arrow.axis("off")
        ax_arrow.set_xlim(0, 1)
        ax_arrow.set_ylim(0, 1)
        ax_arrow.add_patch(
            FancyArrowPatch((0.0, 0.5), (1.0, 0.5), arrowstyle="-|>", mutation_scale=18, lw=2.5, color="#124874")
        )

    fig.suptitle(suptitle, fontsize=13, color="#124874")
    fig.savefig(output_path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
