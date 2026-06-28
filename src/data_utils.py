"""data_utils.py — Inventory, phát hiện duplicate, và group-aware split.

Toàn bộ hàm trong file này là HÀM THUẦN (pure functions) nhận dữ liệu đầu vào
rõ ràng và trả về kết quả — không tự tải dataset, không tự mount Drive, không
gọi Kaggle API. Việc đó nằm trong `notebooks/00_dataset_eda.ipynb`. Thiết kế
này cho phép kiểm tra cú pháp/import nhẹ trên local mà không cần dataset thật
(xem 00_governance/EXPERIMENT_RULES.md, Mục 2).

Phụ thuộc: pandas, numpy, Pillow (PIL), imagehash. Nếu thiếu một thư viện,
import sẽ báo lỗi rõ ràng ngay tại điểm dùng — không có fallback "giả lập".

== Phương pháp tạo image_id (xem ARTIFACT_SCHEMA.md) ==
image_id = sha1(relative_path) dạng hex. Lý do: ổn định và tái lập được bất
kể thứ tự liệt kê file của hệ điều hành/filesystem (os.walk không đảm bảo thứ
tự cố định giữa các lần chạy trên một số hệ thống) — KHÔNG dùng số thứ tự
(index) tăng dần.

== Phương pháp near-duplicate (xem near_duplicate_candidates) ==
Thuật toán: average hash (aHash) qua thư viện `imagehash`, kích thước hash
PHASH_SIZE x PHASH_SIZE bit (mặc định 8x8 = 64 bit). Để tránh so sánh mọi cặp
ảnh O(N^2), dùng kỹ thuật band-LSH: chia 64 bit hash thành PHASH_NUM_BANDS
băng bằng nhau; hai ảnh chỉ được tính Hamming distance đầy đủ nếu trùng nhau
ở ÍT NHẤT một băng. Đây là kỹ thuật xấp xỉ tiêu chuẩn cho near-duplicate
detection trên hash nhị phân (locality-sensitive hashing theo băng).

Giới hạn:
* False negative: hai ảnh có Hamming distance nhỏ nhưng KHÔNG trùng band nào
  sẽ bị bỏ sót (banding là phương pháp xấp xỉ, không đảm bảo recall 100%).
* False positive: hai ảnh trùng một band nhưng Hamming distance tổng > ngưỡng
  sẽ bị loại sau bước kiểm tra Hamming distance đầy đủ (không phải false
  positive cuối cùng, chỉ là candidate pair tạm thời).
* aHash kém bền với thay đổi độ sáng/contrast mạnh hơn pHash (DCT-based) —
  có thể bỏ sót near-duplicate thật nếu hai ảnh chụp cùng lá nhưng điều kiện
  ánh sáng khác nhau rõ rệt.
"""

from __future__ import annotations

import hashlib
import random
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

import numpy as np
import pandas as pd

INVENTORY_COLUMNS = [
    "image_id",
    "relative_path",
    "class_name",
    "class_index",
    "file_extension",
    "file_size_bytes",
    "width",
    "height",
    "channels",
    "decode_status",
    "sha256",
    "perceptual_hash",
    "exact_duplicate_group",
    "near_duplicate_candidate_group",
]

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tif", ".tiff"}


# =============================================================================
# Bước 5 — Tự phát hiện thư mục dataset thật
# =============================================================================


def discover_dataset_root(search_root: Path) -> Path:
    """Tự tìm PACKAGE ROOT thật của dataset — thư mục chứa TOÀN BỘ các
    partition/lớp, không dừng sớm ở một partition con.

    [SỬA LỖI C — audit 2026-06-22, xem 00_governance/DECISION_LOG.md mục
    "Audit độc lập manifest v2 → INVALID_FOR_TRAINING"] Bản cũ (trước sửa)
    chỉ kiểm tra MỘT cấp lồng tại từng candidate riêng lẻ theo thứ tự
    `rglob()` (không đảm bảo thứ tự nông→sâu), nên với dataset có cấu trúc
    'presplit' 2 cấp thật (`tomato/{train,val,test}/<class>/*.jpg`), nó dừng
    lại ngay tại `raw_dataset/tomato/train` (một partition con, sâu hơn
    package root thật `raw_dataset/tomato/`) và coi đó là toàn bộ dataset —
    bỏ sót hoàn toàn `val/`/`test/` anh em. Đã xác nhận lại đúng hành vi này
    trên `run_log.txt` thật của lần chạy `00_dataset_eda_v2.ipynb`
    (dòng "Buoc 5: phat hien thu muc dataset thuc tai: .../raw_dataset/tomato/train").

    Bản sửa: dùng lại chính `detect_class_layout()` (đã hỗ trợ cả 'flat' và
    'presplit', không hard-code tên partition) để THỬ từng candidate theo
    thứ tự BFS (nông trước, sâu sau) bắt đầu từ `search_root`, và trả về
    candidate NÔNG NHẤT mà `detect_class_layout()` không raise lỗi. Vì BFS
    đảm bảo duyệt hết mọi thư mục ở độ sâu d trước khi sang độ sâu d+1, kết
    quả luôn là package root nông nhất hợp lệ — không thể bị "tụt" xuống
    một partition con như trước, vì candidate ở độ sâu nông hơn (package
    root thật) luôn được thử trước và trả về ngay khi hợp lệ.

    KHÔNG giả định trước số lớp, tên lớp, tên partition, hay việc dataset đã
    có train/val/test. Trả về Path tới package root. Nếu không tìm được,
    raise FileNotFoundError với thông báo rõ — KHÔNG tự suy đoán/bịa cấu
    trúc.
    """
    from collections import deque

    search_root = Path(search_root)
    if not search_root.exists():
        raise FileNotFoundError(f"search_root không tồn tại: {search_root}")

    queue = deque([search_root])
    visited: Set[Path] = set()

    while queue:
        candidate = queue.popleft()
        if candidate in visited or not candidate.is_dir():
            continue
        visited.add(candidate)

        try:
            layout = detect_class_layout(candidate)
            if layout:
                return candidate
        except ValueError:
            pass  # candidate này không khớp 'flat' lẫn 'presplit' — đi sâu hơn

        try:
            children = sorted(
                (d for d in candidate.iterdir() if d.is_dir() and not d.name.startswith(".")),
                key=lambda p: p.name,
            )
        except (PermissionError, NotADirectoryError):
            children = []
        queue.extend(children)

    raise FileNotFoundError(
        f"Không tìm thấy thư mục dataset hợp lệ (flat hoặc presplit, theo "
        f"detect_class_layout()) bên trong {search_root}. Kiểm tra lại bước "
        f"tải/giải nén dataset — KHÔNG tự bịa cấu trúc thư mục."
    )


# =============================================================================
# Bước 6 — Phát hiện cấu trúc lớp: "flat" hay "presplit"
# =============================================================================


def detect_class_layout(dataset_root: Path) -> List[Tuple[Optional[str], Path]]:
    """Phân loại cấu trúc thư mục lớp bên trong dataset_root, KHÔNG giả định
    trước, để build_inventory() không hiểu sai tên thư mục split (vd.
    `train/`, `valid/`, `test/`) thành tên lớp bệnh — lỗi này sẽ làm hỏng
    toàn bộ gán nhãn nếu dataset Kaggle đã có sẵn cấu trúc chia tập.

    Trả về danh sách `(group_name_or_None, class_dir)`:

    * **"flat"** — mọi thư mục con cấp 1 của dataset_root đều chứa ảnh TRỰC
      TIẾP (không đệ quy) → mỗi thư mục đó là một lớp thật. Trả về
      `[(None, class_dir), ...]` (group_name luôn None).
    * **"presplit"** — KHÔNG thư mục con cấp 1 nào chứa ảnh trực tiếp, nhưng
      mỗi thư mục con cấp 1 lại chứa các thư mục con cấp 2 có ảnh trực tiếp
      → thư mục cấp 1 là nhóm chia tập có sẵn của nguồn dữ liệu (ví dụ
      `train/`, `valid/`), thư mục cấp 2 mới là lớp thật. Trả về
      `[(group_name, class_dir), ...]` với `group_name` = tên thư mục cấp 1.
      `class_name` lấy từ tên thư mục cấp 2 (không phải tên nhóm) — cùng một
      lớp xuất hiện ở nhiều nhóm (vd. cả `train/` và `valid/`) vẫn được nhận
      diện là MỘT lớp, để class_index nhất quán trên toàn bộ dataset.

      **Quan trọng**: theo quy tắc dự án, nhóm chia tập có sẵn này (nếu có)
      CHỈ dùng để định vị đúng thư mục lớp — KHÔNG được dùng làm split chính
      thức. `relative_path` vẫn giữ nguyên đường dẫn thật (gồm tên nhóm) để
      truy vết, nhưng `group_aware_stratified_split()` sẽ tự xây lại đúng
      70/15/15 từ đầu trên toàn bộ ảnh, bất kể ảnh gốc thuộc nhóm nào (xem
      00_governance/DECISION_LOG.md để biết lý do không giữ split gốc).

    Tiêu chí "chứa ảnh trực tiếp": có ít nhất một file ảnh nằm NGAY trong thư
    mục đó (không đệ quy) — cùng tiêu chí với `discover_dataset_root()`, để
    hai hàm nhất quán với nhau.

    Nếu cấu trúc không rơi rõ vào một trong hai trường hợp trên (ví dụ trộn
    lẫn: một số thư mục cấp 1 có ảnh trực tiếp còn số khác thì không, hoặc
    một nhóm cấp 1 không có ảnh trực tiếp lẫn không có thư mục con hợp lệ) →
    raise `ValueError` rõ ràng. KHÔNG tự đoán cấu trúc — yêu cầu xem xét thủ
    công và ghi quyết định vào `00_governance/DECISION_LOG.md` trước khi xử
    lý tiếp (đúng quy tắc "rebuild trừ khi có lý do học thuật, và phải log").
    """
    dataset_root = Path(dataset_root)
    top_dirs = sorted(
        [d for d in dataset_root.iterdir() if d.is_dir() and not d.name.startswith(".")],
        key=lambda p: p.name,
    )
    if not top_dirs:
        raise ValueError(
            f"Không có thư mục con nào trong {dataset_root} — không thể xác "
            f"định cấu trúc lớp. Không tự bịa danh sách lớp."
        )

    def _has_direct_images(d: Path) -> bool:
        return any(
            f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS for f in d.iterdir()
        )

    flat_flags = [_has_direct_images(d) for d in top_dirs]

    if all(flat_flags):
        return [(None, d) for d in top_dirs]

    if not any(flat_flags):
        layout: List[Tuple[Optional[str], Path]] = []
        for group_dir in top_dirs:
            sub_class_dirs = sorted(
                [
                    d
                    for d in group_dir.iterdir()
                    if d.is_dir() and not d.name.startswith(".")
                ],
                key=lambda p: p.name,
            )
            if not sub_class_dirs:
                raise ValueError(
                    f"Thư mục '{group_dir}' không chứa ảnh trực tiếp và cũng "
                    f"không có thư mục con nào — cấu trúc không khớp 'flat' "
                    f"lẫn 'presplit'. Cần xem xét thủ công và ghi quyết định "
                    f"vào 00_governance/DECISION_LOG.md."
                )
            sub_flags = [_has_direct_images(d) for d in sub_class_dirs]
            if not all(sub_flags):
                missing = [d.name for d, ok in zip(sub_class_dirs, sub_flags) if not ok]
                raise ValueError(
                    f"Thư mục '{group_dir}' (nghi là nhóm chia tập có sẵn) có "
                    f"thư mục con không chứa ảnh trực tiếp: {missing}. Cấu "
                    f"trúc không khớp 'presplit' chuẩn (mỗi lớp phải chứa "
                    f"ảnh trực tiếp). Cần xem xét thủ công và ghi quyết định "
                    f"vào 00_governance/DECISION_LOG.md."
                )
            for class_dir in sub_class_dirs:
                layout.append((group_dir.name, class_dir))
        return layout

    flat_names = [d.name for d, has in zip(top_dirs, flat_flags) if has]
    non_flat_names = [d.name for d, has in zip(top_dirs, flat_flags) if not has]
    raise ValueError(
        f"Cấu trúc dataset hỗn hợp không rõ ràng trong {dataset_root}: thư "
        f"mục {flat_names} chứa ảnh trực tiếp (giống lớp — 'flat') nhưng thư "
        f"mục {non_flat_names} thì không (giống nhóm chia tập — 'presplit'). "
        f"Không tự đoán — cần xem xét thủ công và ghi quyết định vào "
        f"00_governance/DECISION_LOG.md trước khi tiếp tục."
    )


# =============================================================================
# Bước 6-9 — Inventory, decode check, image_id, sha256
# =============================================================================


def generate_image_id(relative_path: str) -> str:
    """image_id ổn định, tái lập được — sha1 hex của relative_path (chuỗi
    UTF-8). KHÔNG dùng số thứ tự phụ thuộc thứ tự liệt kê filesystem."""
    return hashlib.sha1(relative_path.encode("utf-8")).hexdigest()


def compute_sha256(filepath: Path) -> str:
    """SHA256 nội dung file thật (đọc theo khối 1MB, an toàn với ảnh lớn)."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_open_and_inspect(filepath: Path) -> dict:
    """Mở ảnh an toàn, trả về dict {width, height, channels, decode_status,
    perceptual_hash}. Nếu ảnh lỗi/không decode được, width/height/channels/
    perceptual_hash = None và decode_status ghi rõ loại lỗi — KHÔNG bịa giá
    trị thay thế."""
    from PIL import Image, UnidentifiedImageError

    try:
        with Image.open(filepath) as img:
            img.verify()
        # verify() làm hỏng object hiện tại theo tài liệu PIL — mở lại để đọc
        # pixel/kích thước thật.
        with Image.open(filepath) as img2:
            width, height = img2.size
            channels = len(img2.mode)
            phash = compute_perceptual_hash(img2)
        return {
            "width": width,
            "height": height,
            "channels": channels,
            "decode_status": "ok",
            "perceptual_hash": phash,
        }
    except UnidentifiedImageError:
        return {
            "width": None,
            "height": None,
            "channels": None,
            "decode_status": "corrupt:unidentified_image",
            "perceptual_hash": None,
        }
    except Exception as exc:  # noqa: BLE001 — ghi rõ loại lỗi thật, không che giấu
        return {
            "width": None,
            "height": None,
            "channels": None,
            "decode_status": f"corrupt:{type(exc).__name__}",
            "perceptual_hash": None,
        }


def compute_perceptual_hash(pil_image, hash_size: int = 8) -> str:
    """Average hash (aHash) qua thư viện `imagehash`. Trả về chuỗi hex.
    Raise ImportError rõ ràng nếu thiếu thư viện — không có fallback giả."""
    import imagehash

    return str(imagehash.average_hash(pil_image, hash_size=hash_size))


def build_inventory(dataset_root: Path) -> pd.DataFrame:
    """Quét toàn bộ dataset_root và xây inventory đầy đủ.

    Dùng `detect_class_layout()` để xác định lớp thật ở đâu — KHÔNG giả định
    thư mục con cấp 1 luôn là lớp, vì dataset có thể đã có sẵn cấu trúc chia
    tập (`train/`, `valid/`, ...) ở cấp 1, với lớp thật nằm ở cấp 2 (xem
    docstring `detect_class_layout`). class_name lấy từ tên thư mục lớp thật
    (bất kể độ sâu); class_index gán theo thứ tự alphabet của TOÀN BỘ tên
    lớp duy nhất trên mọi nhóm, để cùng một lớp xuất hiện ở nhiều nhóm vẫn
    nhận đúng một class_index — tái lập được.

    Nếu dataset đã có sẵn nhóm chia tập (`presplit`), nhóm đó CHỈ dùng để
    định vị thư mục lớp, không dùng làm split chính thức — official split
    70/15/15 luôn được xây lại từ đầu trên toàn bộ ảnh đã gộp (xem
    `group_aware_stratified_split` và ghi chú quyết định ở DECISION_LOG.md).

    Trả về DataFrame đúng INVENTORY_COLUMNS. Ảnh lỗi vẫn được liệt kê (với
    decode_status khác "ok") — KHÔNG bị loại khỏi inventory, chỉ bị loại khỏi
    split chính thức ở bước sau (xem corrupt_images.csv).
    """
    dataset_root = Path(dataset_root)
    layout = detect_class_layout(dataset_root)

    class_names = sorted({class_dir.name for _, class_dir in layout})
    class_to_index = {name: i for i, name in enumerate(class_names)}

    rows = []
    for _group_name, class_dir in layout:
        class_name = class_dir.name
        image_files = sorted(
            f
            for f in class_dir.rglob("*")
            if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
        )
        for filepath in image_files:
            relative_path = str(filepath.relative_to(dataset_root))
            image_id = generate_image_id(relative_path)
            file_size_bytes = filepath.stat().st_size
            sha256 = compute_sha256(filepath)
            inspect = safe_open_and_inspect(filepath)

            rows.append(
                {
                    "image_id": image_id,
                    "relative_path": relative_path,
                    "class_name": class_name,
                    "class_index": class_to_index[class_name],
                    "file_extension": filepath.suffix.lower(),
                    "file_size_bytes": file_size_bytes,
                    "width": inspect["width"],
                    "height": inspect["height"],
                    "channels": inspect["channels"],
                    "decode_status": inspect["decode_status"],
                    "sha256": sha256,
                    "perceptual_hash": inspect["perceptual_hash"],
                    "exact_duplicate_group": None,
                    "near_duplicate_candidate_group": None,
                }
            )

    if not rows:
        raise ValueError(
            f"detect_class_layout() không báo lỗi nhưng không tìm thấy ảnh "
            f"nào trong {dataset_root}. Không tự bịa dữ liệu — kiểm tra lại "
            f"bước tải/giải nén dataset."
        )

    df = pd.DataFrame(rows, columns=INVENTORY_COLUMNS)
    if df["image_id"].duplicated().any():
        dup_ids = df.loc[df["image_id"].duplicated(), "image_id"].tolist()
        raise AssertionError(
            f"image_id trùng lặp được phát hiện (không nên xảy ra với sha1 "
            f"của relative_path duy nhất): {dup_ids[:5]}..."
        )
    return df, class_to_index


# =============================================================================
# Bước 9 — Exact duplicate + label conflict
# =============================================================================


def compute_exact_duplicate_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Gán exact_duplicate_group = giá trị sha256 (chỉ cho ảnh decode_status
    == 'ok'; ảnh lỗi không có sha256 đáng tin để nhóm theo nội dung pixel,
    nhưng sha256 vẫn được tính trên bytes file nên vẫn gán được — ảnh lỗi
    KHÔNG bị loại khỏi group theo bytes, vì hai file giống byte-for-byte vẫn
    là duplicate dù có decode được hay không).

    Mọi ảnh, kể cả ảnh không trùng ảnh nào khác, đều có exact_duplicate_group
    (chính là sha256 của nó) — nhóm kích thước 1 vẫn là một "group" hợp lệ.
    """
    df = df.copy()
    df["exact_duplicate_group"] = df["sha256"]
    return df


def detect_label_conflicts(df: pd.DataFrame) -> Tuple[pd.DataFrame, Set[str]]:
    """Tìm các exact_duplicate_group có >1 class_name khác nhau.

    KHÔNG tự sửa, KHÔNG tự xóa. Trả về (conflicts_df, conflict_group_ids) để
    notebook xuất `duplicate_label_conflicts.csv` và loại các group này khỏi
    split chính thức cho đến khi người dùng xem xét.
    """
    group_class_counts = df.groupby("exact_duplicate_group")["class_name"].nunique()
    conflict_groups = set(group_class_counts[group_class_counts > 1].index)

    conflicts_df = df[df["exact_duplicate_group"].isin(conflict_groups)].sort_values(
        ["exact_duplicate_group", "class_name", "relative_path"]
    )
    return conflicts_df, conflict_groups


def build_exact_duplicate_report(df: pd.DataFrame) -> pd.DataFrame:
    """Báo cáo các exact_duplicate_group có >1 ảnh (duplicate thật), kèm số
    lượng ảnh trong group và danh sách relative_path."""
    group_sizes = df.groupby("exact_duplicate_group").size()
    dup_group_ids = group_sizes[group_sizes > 1].index
    report_rows = []
    for gid in dup_group_ids:
        members = df[df["exact_duplicate_group"] == gid]
        report_rows.append(
            {
                "exact_duplicate_group": gid,
                "num_images": len(members),
                "class_names": ",".join(sorted(members["class_name"].unique())),
                "relative_paths": ";".join(sorted(members["relative_path"])),
            }
        )
    return pd.DataFrame(report_rows)


# =============================================================================
# Bước 10 — Near-duplicate candidate (band-LSH, tránh O(N^2))
# =============================================================================


def _hex_hash_to_bitstring(hex_hash: str, hash_size: int) -> str:
    num_bits = hash_size * hash_size
    return bin(int(hex_hash, 16))[2:].zfill(num_bits)


def _hamming_distance_hex(hex_a: str, hex_b: str) -> int:
    return bin(int(hex_a, 16) ^ int(hex_b, 16)).count("1")


def near_duplicate_candidates(
    df: pd.DataFrame,
    hash_size: int = 8,
    hamming_threshold: int = 5,
    num_bands: int = 4,
    max_pairs_to_report: int = 5000,
    seed: int = 42,
) -> Tuple[pd.DataFrame, dict]:
    """Tìm cặp ảnh near-duplicate candidate bằng band-LSH trên perceptual_hash.

    Chỉ xét ảnh decode_status == 'ok' và đã có exact_duplicate_group khác
    nhau (near-duplicate giữa ảnh ĐÃ exact-duplicate là dư thừa, vì chúng đã
    cùng group rồi).

    Trả về (candidates_df, meta) với meta ghi rõ: thuật toán, hash_size,
    threshold, num_bands, tổng số candidate pairs tìm được trước khi lấy mẫu,
    và có bị sample không.
    """
    valid = df[df["decode_status"] == "ok"].copy()
    num_bits = hash_size * hash_size
    band_size = num_bits // num_bands

    buckets: Dict[Tuple[int, str], List[int]] = defaultdict(list)
    bitstrings = {}
    for idx, row in valid.iterrows():
        bits = _hex_hash_to_bitstring(row["perceptual_hash"], hash_size)
        bitstrings[idx] = bits
        for band_idx in range(num_bands):
            band_key = bits[band_idx * band_size : (band_idx + 1) * band_size]
            buckets[(band_idx, band_key)].append(idx)

    candidate_pairs: Set[Tuple[int, int]] = set()
    for members in buckets.values():
        if len(members) < 2:
            continue
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                a, b = members[i], members[j]
                pair = (a, b) if a < b else (b, a)
                candidate_pairs.add(pair)

    rows = []
    for a_idx, b_idx in candidate_pairs:
        row_a, row_b = valid.loc[a_idx], valid.loc[b_idx]
        if row_a["exact_duplicate_group"] == row_b["exact_duplicate_group"]:
            continue  # đã là exact duplicate, bỏ qua để tránh trùng lặp thông tin
        dist = _hamming_distance_hex(row_a["perceptual_hash"], row_b["perceptual_hash"])
        if dist <= hamming_threshold:
            rows.append(
                {
                    "image_id_a": row_a["image_id"],
                    "image_id_b": row_b["image_id"],
                    "relative_path_a": row_a["relative_path"],
                    "relative_path_b": row_b["relative_path"],
                    "class_name_a": row_a["class_name"],
                    "class_name_b": row_b["class_name"],
                    "hamming_distance": dist,
                }
            )

    total_found = len(rows)
    sampled = False
    if total_found > max_pairs_to_report:
        rng = random.Random(seed)
        rows = rng.sample(rows, max_pairs_to_report)
        sampled = True

    candidates_df = pd.DataFrame(
        rows,
        columns=[
            "image_id_a",
            "image_id_b",
            "relative_path_a",
            "relative_path_b",
            "class_name_a",
            "class_name_b",
            "hamming_distance",
        ],
    )
    # Luôn gán cột "sampled" với đúng schema cố định (7 cột + "sampled" = 8),
    # kể cả khi rows rỗng (không tìm thấy candidate nào) — tránh trả về
    # DataFrame chỉ có 1 cột "sampled" và thiếu 7 cột còn lại (lỗi đã phát
    # hiện và sửa khi hoàn thiện Notebook 00, xem DECISION_LOG.md).
    candidates_df["sampled"] = sampled

    meta = {
        "algorithm": "average_hash (aHash) qua thư viện imagehash",
        "hash_size": hash_size,
        "hamming_threshold": hamming_threshold,
        "num_bands": num_bands,
        "total_candidate_pairs_found": total_found,
        "pairs_reported": len(rows),
        "sampled": sampled,
        "computation_limit_note": (
            "Dùng band-LSH (chia hash thành num_bands băng, chỉ so sánh đầy "
            "đủ các ảnh trùng band) để tránh so sánh O(N^2) toàn bộ ảnh. "
            "Có thể bỏ sót một số cặp near-duplicate thật nếu chúng không "
            "trùng band nào (false negative)."
        ),
    }
    return candidates_df, meta


def assign_near_duplicate_groups(df: pd.DataFrame, candidates_df: pd.DataFrame) -> pd.Series:
    """Gán giá trị cột `near_duplicate_candidate_group` cho từng ảnh, dựa trên
    các cặp candidate đã tìm được từ `near_duplicate_candidates()`.

    Dùng thuật toán union-find: nếu A~B và B~C là hai candidate pair (dù A~C
    có thể không trực tiếp là candidate pair), cả ba được gộp vào CÙNG một
    group bắc cầu — đây là hệ quả tự nhiên của khái niệm "cụm ảnh gần giống
    nhau", không phải lỗi logic.

    Ảnh không nằm trong bất kỳ candidate pair nào (không có near-duplicate
    nào được tìm thấy với cấu hình hash_size/threshold/num_bands hiện tại)
    nhận giá trị `None` — KHÔNG gán group giả.

    group_id là chuỗi tái lập được (`"nd_" + 12 ký tự đầu của image_id nhỏ
    nhất theo thứ tự alphabet trong cụm`) — KHÔNG dùng số thứ tự tăng dần phụ
    thuộc thứ tự xử lý candidate pairs.

    Trả về `pd.Series` cùng index với `df`.
    """
    parent: Dict[str, str] = {}

    def find(x: str) -> str:
        root = x
        while parent.get(root, root) != root:
            root = parent.get(root, root)
        return root

    def union(a: str, b: str) -> None:
        parent.setdefault(a, a)
        parent.setdefault(b, b)
        ra, rb = find(a), find(b)
        if ra != rb:
            # Gộp theo thứ tự alphabet để tái lập được, không phụ thuộc thứ
            # tự xử lý các candidate pairs.
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    if not candidates_df.empty:
        for _, row in candidates_df.iterrows():
            union(row["image_id_a"], row["image_id_b"])

    group_of: Dict[str, str] = {}
    for image_id in set(parent.keys()):
        root = find(image_id)
        group_of[image_id] = f"nd_{root[:12]}"

    return df["image_id"].map(lambda iid: group_of.get(iid))


# =============================================================================
# Bước 11 — Group-aware stratified split (70/15/15)
# =============================================================================


@dataclass
class SplitGroup:
    group_id: str
    class_name: str
    image_count: int
    image_ids: List[str]


def _build_split_groups(
    df: pd.DataFrame, excluded_groups: Set[str]
) -> List[SplitGroup]:
    eligible = df[
        (df["decode_status"] == "ok") & (~df["exact_duplicate_group"].isin(excluded_groups))
    ]
    groups = []
    for gid, members in eligible.groupby("exact_duplicate_group"):
        class_names = members["class_name"].unique()
        # Conflict groups đã bị loại trước khi gọi hàm này (excluded_groups),
        # nên tại đây mỗi group chỉ còn đúng 1 class_name.
        assert len(class_names) == 1, (
            f"Group {gid} vẫn còn nhiều class_name sau khi loại conflict — "
            f"kiểm tra lại detect_label_conflicts()."
        )
        groups.append(
            SplitGroup(
                group_id=gid,
                class_name=class_names[0],
                image_count=len(members),
                image_ids=members["image_id"].tolist(),
            )
        )
    return groups


def group_aware_stratified_split(
    df: pd.DataFrame,
    train_ratio: float,
    val_ratio: float,
    test_ratio: float,
    seed: int,
    excluded_groups: Optional[Set[str]] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """Chia 70/15/15 theo nguyên tắc: exact_duplicate_group là đơn vị không
    thể tách (toàn bộ ảnh trong một group luôn về cùng một split).

    Thuật toán (heuristic tham lam, có giải thích — KHÔNG dùng stratified
    split thông thường trên từng file):
    1. Loại các group trong `excluded_groups` (ví dụ conflict groups) — KHÔNG
       lặng lẽ bỏ ảnh, notebook phải log rõ số ảnh bị loại và lý do.
    2. Với mỗi class, xáo trộn (shuffle) danh sách group bằng RNG có seed cố
       định (tái lập được).
    3. Lần lượt gán từng group vào split đang "thiếu" nhiều nhất so với chỉ
       tiêu ảnh của class đó trong split (greedy theo deficit lớn nhất, hoà
       thì ưu tiên train → val → test để tái lập được tuyệt đối).
    4. Sau khi xử lý hết group, tính tỉ lệ thật đạt được so với tỉ lệ mục
       tiêu và ghi sai lệch vào split_report.

    KHÔNG dùng vì: hàm split ngẫu nhiên/stratify thông thường của scikit-learn
    (`train_test_split(..., stratify=...)`) coi mỗi ẢNH là một đơn vị độc lập,
    có thể chia hai ảnh trong cùng exact_duplicate_group vào hai split khác
    nhau → vi phạm rule "duplicate group không xuất hiện ở nhiều split".

    Trả về (train_df, val_df, test_df, split_report).
    """
    excluded_groups = excluded_groups or set()
    groups = _build_split_groups(df, excluded_groups)

    by_class: Dict[str, List[SplitGroup]] = defaultdict(list)
    for g in groups:
        by_class[g.class_name].append(g)

    assignment: Dict[str, str] = {}  # group_id -> "train"/"val"/"test"
    per_class_report = {}

    for class_name, class_groups in by_class.items():
        rng = random.Random(f"{seed}:{class_name}")
        shuffled = class_groups[:]
        rng.shuffle(shuffled)

        total_images = sum(g.image_count for g in shuffled)
        targets = {
            "train": train_ratio * total_images,
            "val": val_ratio * total_images,
            "test": test_ratio * total_images,
        }
        current = {"train": 0, "val": 0, "test": 0}

        for g in shuffled:
            deficits = {
                split: targets[split] - current[split] for split in ("train", "val", "test")
            }
            chosen = max(("train", "val", "test"), key=lambda s: (deficits[s], -("train", "val", "test").index(s)))
            assignment[g.group_id] = chosen
            current[chosen] += g.image_count

        actual_ratios = {
            split: (current[split] / total_images if total_images else 0.0)
            for split in ("train", "val", "test")
        }
        per_class_report[class_name] = {
            "total_images": total_images,
            "target_ratios": {"train": train_ratio, "val": val_ratio, "test": test_ratio},
            "actual_counts": current,
            "actual_ratios": actual_ratios,
        }

    df_eligible = df[
        (df["decode_status"] == "ok") & (~df["exact_duplicate_group"].isin(excluded_groups))
    ].copy()
    df_eligible["split"] = df_eligible["exact_duplicate_group"].map(assignment)

    train_df = df_eligible[df_eligible["split"] == "train"].drop(columns=["split"])
    val_df = df_eligible[df_eligible["split"] == "val"].drop(columns=["split"])
    test_df = df_eligible[df_eligible["split"] == "test"].drop(columns=["split"])

    overall_total = len(df_eligible)
    overall_report = {
        "train": {
            "count": len(train_df),
            "ratio_actual": len(train_df) / overall_total if overall_total else 0.0,
            "ratio_target": train_ratio,
        },
        "val": {
            "count": len(val_df),
            "ratio_actual": len(val_df) / overall_total if overall_total else 0.0,
            "ratio_target": val_ratio,
        },
        "test": {
            "count": len(test_df),
            "ratio_actual": len(test_df) / overall_total if overall_total else 0.0,
            "ratio_target": test_ratio,
        },
        "num_excluded_groups": len(excluded_groups),
        "num_images_excluded_due_to_conflict": len(
            df[df["exact_duplicate_group"].isin(excluded_groups)]
        ),
        "num_images_excluded_due_to_corrupt": len(df[df["decode_status"] != "ok"]),
    }

    split_report = {
        "algorithm": (
            "Group-aware greedy stratified split: exact_duplicate_group là "
            "đơn vị không thể tách; gán greedy theo deficit lớn nhất trong "
            "mỗi class, seed cố định để tái lập."
        ),
        "seed": seed,
        "overall": overall_report,
        "per_class": per_class_report,
    }
    return train_df, val_df, test_df, split_report


# =============================================================================
# Bước 13 — Assertions chống leakage
# =============================================================================


def validate_no_leakage(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    class_mapping: Dict[str, int],
) -> dict:
    """Chạy toàn bộ assertion chống leakage theo yêu cầu. Raise AssertionError
    với thông báo rõ ràng ngay khi phát hiện vi phạm đầu tiên — notebook PHẢI
    dừng lại, không được tự "sửa" rồi tiếp tục.

    Trả về dict báo cáo (split_validation_report) nếu mọi assertion pass.
    """
    splits = {"train": train_df, "val": val_df, "test": test_df}

    for key_col in ["image_id", "relative_path", "sha256", "exact_duplicate_group"]:
        seen: Dict[object, str] = {}
        for split_name, split_df in splits.items():
            for value in split_df[key_col]:
                if value in seen and seen[value] != split_name:
                    raise AssertionError(
                        f"LEAKAGE: {key_col}={value!r} xuất hiện ở cả split "
                        f"'{seen[value]}' và '{split_name}'."
                    )
                seen[value] = split_name

    for split_name, split_df in splits.items():
        bad = split_df[split_df["decode_status"] != "ok"]
        if not bad.empty:
            raise AssertionError(
                f"Split '{split_name}' chứa {len(bad)} ảnh có decode_status "
                f"khác 'ok' — ảnh lỗi không được phép nằm trong manifest."
            )

    for split_name, split_df in splits.items():
        for _, row in split_df[["class_name", "class_index"]].drop_duplicates().iterrows():
            expected = class_mapping.get(row["class_name"])
            if expected != row["class_index"]:
                raise AssertionError(
                    f"class_index không khớp class_mapping.json cho lớp "
                    f"'{row['class_name']}' trong split '{split_name}': "
                    f"manifest={row['class_index']}, mapping={expected}."
                )

    all_classes_in_data = set(train_df["class_name"]) | set(val_df["class_name"]) | set(
        test_df["class_name"]
    )
    missing_per_split = {}
    for split_name, split_df in splits.items():
        present = set(split_df["class_name"])
        missing = all_classes_in_data - present
        if missing:
            missing_per_split[split_name] = sorted(missing)

    total_ratio = sum(len(split_df) for split_df in splits.values())
    ratio_check = {
        split_name: (len(split_df) / total_ratio if total_ratio else 0.0)
        for split_name, split_df in splits.items()
    }
    ratio_sum = sum(ratio_check.values())
    if total_ratio > 0 and abs(ratio_sum - 1.0) > 1e-6:
        raise AssertionError(f"Tổng tỉ lệ split không xấp xỉ 1.0: {ratio_sum}")

    report = {
        "status": "PASS",
        "checks": [
            "image_id không trùng giữa các split",
            "relative_path không trùng giữa các split",
            "sha256 không trùng giữa các split",
            "exact_duplicate_group không trùng giữa các split",
            "không có ảnh decode_status != 'ok' trong manifest",
            "class_index nhất quán với class_mapping.json",
            "tổng tỉ lệ split xấp xỉ 1.0",
        ],
        "split_sizes": {k: len(v) for k, v in splits.items()},
        "split_ratios_actual": ratio_check,
        "classes_missing_per_split": missing_per_split,
    }
    if missing_per_split:
        report["warning"] = (
            "Một số lớp không có mặt đủ trong cả ba split — có thể do lớp đó "
            "có quá ít ảnh/group so với tỉ lệ 70/15/15. Đây là cảnh báo, "
            "không phải lỗi chặn dừng, nhưng cần xem xét trước khi huấn luyện."
        )
    return report


# =============================================================================
# Checksums cho artifact_checksums.json
# =============================================================================


def compute_file_checksums(paths: Dict[str, Path]) -> Dict[str, str]:
    """Tính sha256 cho từng file artifact quan trọng. Bỏ qua (ghi None) nếu
    file chưa tồn tại tại thời điểm gọi — không bịa checksum."""
    result = {}
    for name, path in paths.items():
        path = Path(path)
        result[name] = compute_sha256(path) if path.exists() else None
    return result


# =============================================================================
# === BỔ SUNG v3 (2026-06-22) — Sửa source-lineage leakage (audit FAIL) =====
# =============================================================================
#
# Toàn bộ hàm dưới đây là HÀM MỚI, KHÔNG sửa/xoá bất kỳ hàm v2 nào ở trên
# (trừ discover_dataset_root(), đã sửa tại chỗ vì là lỗi thật — Lỗi C, xem
# DECISION_LOG.md). Lý do tách riêng: `notebooks/00_dataset_eda_v2.ipynb`
# đã đóng băng (frozen) một bản sao văn bản của các hàm v2 qua `%%writefile`
# tại thời điểm tạo notebook đó — sửa các hàm v2 ở đây không làm thay đổi
# notebook v2 đã tạo, nhưng vẫn nên giữ riêng để không phá vỡ khả năng đọc
# lại lịch sử/so sánh v2 với v3 trong `src/`.
#
# Bốn lỗi được sửa (xem 00_governance/DECISION_LOG.md, mục "Audit độc lập
# manifest v2 → INVALID_FOR_TRAINING", 2026-06-22):
#   Lỗi A — source-lineage leakage (parse_source_basename, assign_source_groups)
#   Lỗi B — near-duplicate connected component không đáng tin
#           (near_duplicate_candidates_v3 — cùng lớp, không transitive)
#   Lỗi C — kiểm kê dataset thiếu (đã sửa discover_dataset_root + thêm
#           build_dataset_tree_summary/build_dataset_partition_summary)
#   Lỗi D — exact duplicate vẫn tính trong evaluation
#           (select_exact_duplicate_representatives)


INVENTORY_COLUMNS_V3 = [
    "image_id",
    "relative_path",
    "class_name",
    "class_index",
    "source_partition",
    "file_extension",
    "file_size_bytes",
    "width",
    "height",
    "channels",
    "decode_status",
    "sha256",
    "perceptual_hash",
    "perceptual_hash_dhash",
    "exact_duplicate_group",
    "near_duplicate_candidate_group",
    "is_exact_duplicate",
    "selected_for_split",
    "exclusion_reason",
    "source_group_id",
    "source_group_method",
]

_INVENTORY_COLUMNS_V3_BASE = [
    "image_id",
    "relative_path",
    "class_name",
    "class_index",
    "source_partition",
    "file_extension",
    "file_size_bytes",
    "width",
    "height",
    "channels",
    "decode_status",
    "sha256",
    "perceptual_hash",
    "perceptual_hash_dhash",
    "exact_duplicate_group",
    "near_duplicate_candidate_group",
]


# -----------------------------------------------------------------------------
# Sec 3 — Kiểm kê toàn bộ cây dataset (partition-aware)
# -----------------------------------------------------------------------------


def build_dataset_tree_summary(package_root: Path) -> dict:
    """Mô tả TOÀN BỘ cây thư mục dưới `package_root` — chỉ ghi lại quan sát
    thật (số ảnh trực tiếp, số thư mục con của từng thư mục), KHÔNG suy diễn
    cấu trúc. Dùng để xuất `dataset_tree_summary.json`, cho phép người dùng
    tự kiểm tra lại không có partition nào (`val/`, `validation/`, `test/`,
    …) bị bỏ sót so với những gì `detect_class_layout()` đã nhận diện.
    """
    package_root = Path(package_root)
    directories = []
    for d in sorted(
        [package_root] + [p for p in package_root.rglob("*") if p.is_dir()],
        key=lambda p: str(p.relative_to(package_root)) if p != package_root else "",
    ):
        try:
            entries = list(d.iterdir())
        except (PermissionError, NotADirectoryError):
            entries = []
        direct_images = [
            f for f in entries if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
        ]
        subdirs = [c for c in entries if c.is_dir() and not c.name.startswith(".")]
        directories.append(
            {
                "relative_dir": (
                    "." if d == package_root else str(d.relative_to(package_root))
                ),
                "num_direct_images": len(direct_images),
                "num_subdirs": len(subdirs),
            }
        )

    layout = detect_class_layout(package_root)
    partitions = sorted({g for g, _ in layout if g is not None})
    return {
        "package_root": str(package_root),
        "layout_type": "presplit" if partitions else "flat",
        "partitions_detected": partitions,
        "num_class_dir_entries_total": len(layout),
        "num_unique_classes": len({c.name for _, c in layout}),
        "directories": directories,
    }


def build_dataset_partition_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Sec 3 — bảng `Partition | Class | Number of images` từ inventory đã
    có cột `source_partition` (None nếu layout là 'flat', không có
    partition gốc nào trong dataset). Dùng để in trước khi re-split và xuất
    `dataset_partition_summary.csv`."""
    work = df.copy()
    work["source_partition"] = work["source_partition"].fillna("(flat — không có partition gốc)")
    summary = (
        work.groupby(["source_partition", "class_name"])
        .size()
        .reset_index(name="num_images")
        .rename(columns={"source_partition": "partition", "class_name": "class"})
        .sort_values(["partition", "class"])
        .reset_index(drop=True)
    )
    return summary


# -----------------------------------------------------------------------------
# Sec 4 — source_group_id từ tên file (filename lineage parser)
# -----------------------------------------------------------------------------

# Khớp đuôi "_<uuid>.<ext>" do bước augmentation thêm vào cuối tên file gốc,
# vd "..._0c93d5fb-dc46-44f8-aba1-6621a9ef7b43.JPG". Đã kiểm chứng khớp
# 909/909 trường hợp thật trong dataset_inventory.csv thật (không phải dữ
# liệu giả lập) khi audit ngày 2026-06-22.
AUGMENTATION_UUID_SUFFIX_RE = re.compile(
    r"_[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
    r"\.(jpg|jpeg|png|bmp|gif|tif|tiff)$",
    re.IGNORECASE,
)


def parse_source_basename(class_name: str, basename: str) -> Tuple[str, str]:
    """Sec 4 — phục hồi "tên ảnh nguồn" (source basename) từ basename thật
    của một file trong dataset, KHÔNG đoán mò.

    Quy trình (khớp 100% — 909/909 — với dữ liệu thật quan sát được):
    1. Nếu basename bắt đầu bằng `"<class_name>_original_"`: đây là file đã
       qua augmentation. Bỏ tiền tố này.
    2. Trên phần còn lại, nếu có khớp đuôi UUID-augmentation
       (`AUGMENTATION_UUID_SUFFIX_RE`): bỏ đuôi đó → phần còn lại CHÍNH XÁC
       là basename của file gốc (plain) tương ứng trong cùng thư mục lớp
       (đã kiểm chứng thật, không phải giả định) → method =
       "stripped_prefix_and_uuid_suffix".
    3. Nếu không khớp đuôi UUID (có tiền tố `_original_` nhưng không có
       UUID rõ ràng ở cuối) → giữ phần còn lại sau khi bỏ tiền tố, đánh dấu
       method = "stripped_prefix_no_uuid_suffix_fallback" (KHÔNG đoán thêm).
    4. Nếu basename không có tiền tố `"<class_name>_original_"` → đây là
       file "plain" (không augmentation) → source basename = basename gốc,
       method = "no_augmentation_prefix".
    5. Nếu sau các bước trên kết quả là chuỗi rỗng (không nên xảy ra với dữ
       liệu thật) → fallback an toàn: dùng lại basename gốc nguyên vẹn,
       method = "unparseable_fallback_full_basename" — KHÔNG đoán/bịa.

    Trả về (source_basename, method). `source_group_id` (xem
    `compute_source_group_id`) được tính từ `(class_name, source_basename)`
    — luôn xác định, tái lập được, không phụ thuộc thứ tự xử lý.
    """
    prefix = f"{class_name}_original_"
    if basename.startswith(prefix):
        remainder = basename[len(prefix):]
        match = AUGMENTATION_UUID_SUFFIX_RE.search(remainder)
        if match:
            source_basename = remainder[: match.start()]
            method = "stripped_prefix_and_uuid_suffix"
        else:
            source_basename = remainder
            method = "stripped_prefix_no_uuid_suffix_fallback"
    else:
        source_basename = basename
        method = "no_augmentation_prefix"

    if not source_basename:
        source_basename = basename
        method = "unparseable_fallback_full_basename"

    return source_basename, method


def compute_source_group_id(class_name: str, source_basename: str) -> str:
    """sg_<16 ký tự hex đầu của sha1(class_name::source_basename)> — tái lập
    được, không phụ thuộc thứ tự xử lý. Gộp class_name vào key để tránh hai
    lớp khác nhau vô tình có cùng source_basename bị nhận nhầm là 1 nguồn."""
    key = f"{class_name}::{source_basename}"
    return "sg_" + hashlib.sha1(key.encode("utf-8")).hexdigest()[:16]


def assign_source_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Thêm cột `source_group_id`, `source_group_method` vào `df` dựa trên
    `class_name` + basename của `relative_path` (xem `parse_source_basename`,
    `compute_source_group_id`). Không sửa cột nào khác, không xoá dòng nào."""
    df = df.copy()
    basenames = df["relative_path"].apply(lambda p: Path(p).name)
    parsed = [
        parse_source_basename(c, b) for c, b in zip(df["class_name"], basenames)
    ]
    source_basenames = [p[0] for p in parsed]
    methods = [p[1] for p in parsed]
    df["source_group_id"] = [
        compute_source_group_id(c, sb)
        for c, sb in zip(df["class_name"], source_basenames)
    ]
    df["source_group_method"] = methods
    return df


def build_source_lineage_report(df: pd.DataFrame) -> pd.DataFrame:
    """`source_lineage_report.csv` — mỗi dòng 1 source_group_id có >1 ảnh,
    kèm danh sách relative_path, class, partition, có bắt chéo partition gốc
    hay không."""
    rows = []
    for gid, members in df.groupby("source_group_id"):
        if len(members) <= 1:
            continue
        partitions = sorted(
            {p for p in members["source_partition"].dropna().unique()}
        )
        rows.append(
            {
                "source_group_id": gid,
                "class_name": members["class_name"].iloc[0],
                "num_images": len(members),
                "num_distinct_sha256": members["sha256"].nunique(),
                "source_partitions_involved": ",".join(partitions) if partitions else "",
                "crosses_source_partition": len(partitions) > 1,
                "relative_paths": ";".join(sorted(members["relative_path"])),
                "source_group_methods": ",".join(sorted(members["source_group_method"].unique())),
            }
        )
    return pd.DataFrame(rows).sort_values("source_group_id").reset_index(drop=True)


def build_source_group_summary(df: pd.DataFrame) -> dict:
    """`source_group_summary.json` — số liệu tổng hợp theo phương pháp parse
    và theo lớp, để kiểm tra nhanh không có fallback bất thường."""
    method_counts = df["source_group_method"].value_counts().to_dict()
    multi_image_groups = df.groupby("source_group_id").size()
    multi_image_groups = multi_image_groups[multi_image_groups > 1]
    return {
        "total_images": len(df),
        "total_unique_source_groups": df["source_group_id"].nunique(),
        "num_source_groups_with_multiple_images": int(len(multi_image_groups)),
        "num_images_in_multi_image_source_groups": int(multi_image_groups.sum()),
        "parse_method_counts": method_counts,
        "num_parse_fallback_cases": int(
            method_counts.get("unparseable_fallback_full_basename", 0)
        ),
    }


def build_source_group_parse_failures(df: pd.DataFrame) -> pd.DataFrame:
    """`source_group_parse_failures.csv` — các dòng dùng fallback an toàn
    (không parse được rõ ràng theo quy tắc chính), để xem xét thủ công. Có
    thể trả về DataFrame rỗng nếu không có trường hợp nào (đã quan sát thật
    là trường hợp này trên dataset Kaggle hiện tại)."""
    failures = df[df["source_group_method"] == "unparseable_fallback_full_basename"]
    return failures[
        ["image_id", "relative_path", "class_name", "source_group_id", "source_group_method"]
    ].reset_index(drop=True)


def build_source_group_cross_partition_report(df: pd.DataFrame) -> pd.DataFrame:
    """`source_group_cross_partition_report.csv` — source_group_id có ảnh
    nằm ở NHIỀU partition GỐC của dataset (vd. cả `train/` và `val/` gốc của
    Kaggle, nếu dataset có sẵn presplit) — khác với việc bắt chéo SPLIT
    70/15/15 chính thức của dự án (xem `validate_source_group_split` cho
    việc đó)."""
    rows = []
    for gid, members in df.groupby("source_group_id"):
        partitions = sorted({p for p in members["source_partition"].dropna().unique()})
        if len(partitions) > 1:
            rows.append(
                {
                    "source_group_id": gid,
                    "class_name": members["class_name"].iloc[0],
                    "num_images": len(members),
                    "source_partitions_involved": ",".join(partitions),
                    "relative_paths": ";".join(sorted(members["relative_path"])),
                }
            )
    return pd.DataFrame(rows)


# -----------------------------------------------------------------------------
# Sec 5 — Exact-duplicate representative selection
# -----------------------------------------------------------------------------


def _has_augmentation_marker(class_name: str, relative_path: str) -> bool:
    basename = Path(relative_path).name
    return basename.startswith(f"{class_name}_original_")


def select_exact_duplicate_representatives(df: pd.DataFrame) -> pd.DataFrame:
    """Sec 5 — với mỗi `sha256` có >1 ảnh, chọn đúng 1 ảnh đại diện
    (representative) để dùng cho split/đánh giá chính thức:

    1. Ưu tiên ảnh KHÔNG mang dấu hiệu augmentation (basename không bắt đầu
       bằng `"<class_name>_original_"`).
    2. Nếu hoà (nhiều ảnh cùng thoả/cùng không thoả điều kiện 1), chọn
       `relative_path` nhỏ nhất theo thứ tự từ điển (tái lập được tuyệt
       đối, không phụ thuộc thứ tự liệt kê filesystem).

    KHÔNG xoá ảnh nào khỏi `df` — mọi ảnh không được chọn vẫn còn trong
    inventory, chỉ được gán `selected_for_split=False`,
    `exclusion_reason="exact_duplicate_non_representative"`.

    Nếu một group `sha256` có >1 `class_name` (label conflict — cùng nội
    dung byte nhưng nhãn khác) → KHÔNG tự chọn đại diện cho group đó, vì đây
    là tình huống cần quyết định thủ công của người dùng (xem
    `detect_label_conflicts`, đã có từ v2) — các ảnh trong group xung đột
    vẫn được gán `is_exact_duplicate=True` nhưng `selected_for_split=False`,
    `exclusion_reason="label_conflict_requires_manual_review"`.
    """
    df = df.copy()
    df["is_exact_duplicate"] = df.groupby("sha256")["sha256"].transform("size") > 1
    df["selected_for_split"] = True
    df["exclusion_reason"] = None

    for sha, group in df.groupby("sha256"):
        if len(group) <= 1:
            continue
        if group["class_name"].nunique() > 1:
            df.loc[group.index, "selected_for_split"] = False
            df.loc[group.index, "exclusion_reason"] = "label_conflict_requires_manual_review"
            continue

        has_marker = group.apply(
            lambda r: _has_augmentation_marker(r["class_name"], r["relative_path"]), axis=1
        )
        pool = group[~has_marker] if (~has_marker).any() else group
        representative_path = sorted(pool["relative_path"])[0]

        non_rep_idx = group.index[group["relative_path"] != representative_path]
        df.loc[non_rep_idx, "selected_for_split"] = False
        df.loc[non_rep_idx, "exclusion_reason"] = "exact_duplicate_non_representative"

    return df


def build_exact_duplicate_selection_report(df: pd.DataFrame) -> pd.DataFrame:
    """`exact_duplicate_selection_report.csv` — mỗi dòng 1 group sha256 có
    >1 ảnh, ghi rõ ảnh nào được chọn làm đại diện và ảnh nào bị loại + lý
    do."""
    dup_groups = df[df["is_exact_duplicate"]]
    rows = []
    for sha, group in dup_groups.groupby("sha256"):
        rep = group[group["selected_for_split"]]
        rows.append(
            {
                "sha256": sha,
                "num_images": len(group),
                "class_names": ",".join(sorted(group["class_name"].unique())),
                "representative_relative_path": (
                    rep["relative_path"].iloc[0] if not rep.empty else None
                ),
                "excluded_relative_paths": ";".join(
                    sorted(group.loc[~group["selected_for_split"], "relative_path"])
                ),
                "exclusion_reason": (
                    group.loc[~group["selected_for_split"], "exclusion_reason"].iloc[0]
                    if (~group["selected_for_split"]).any()
                    else None
                ),
            }
        )
    return pd.DataFrame(rows).sort_values("sha256").reset_index(drop=True)


# -----------------------------------------------------------------------------
# Sec 3+5 — build_inventory_v3 (kiểm kê toàn bộ tree + source_group + dedup)
# -----------------------------------------------------------------------------


def compute_dhash(pil_image, hash_size: int = 8) -> str:
    """dHash (difference hash) qua thư viện `imagehash` — Sec 7 ưu tiên
    dHash/pHash hơn aHash cho mục đích chẩn đoán near-duplicate (bền hơn với
    thay đổi sáng/contrast). Raise ImportError rõ ràng nếu thiếu thư viện."""
    import imagehash

    return str(imagehash.dhash(pil_image, hash_size=hash_size))


def safe_open_and_inspect_v3(filepath: Path) -> dict:
    """Giống `safe_open_and_inspect()` (v2) nhưng tính THÊM dHash
    (`perceptual_hash_dhash`) bên cạnh aHash (`perceptual_hash`, giữ lại để
    tương thích/so sánh), phục vụ Sec 7 (near-duplicate ưu tiên dHash/pHash)."""
    from PIL import Image, UnidentifiedImageError

    try:
        with Image.open(filepath) as img:
            img.verify()
        with Image.open(filepath) as img2:
            width, height = img2.size
            channels = len(img2.mode)
            ahash = compute_perceptual_hash(img2)
            dhash = compute_dhash(img2)
        return {
            "width": width,
            "height": height,
            "channels": channels,
            "decode_status": "ok",
            "perceptual_hash_ahash": ahash,
            "perceptual_hash_dhash": dhash,
        }
    except UnidentifiedImageError:
        return {
            "width": None,
            "height": None,
            "channels": None,
            "decode_status": "corrupt:unidentified_image",
            "perceptual_hash_ahash": None,
            "perceptual_hash_dhash": None,
        }
    except Exception as exc:  # noqa: BLE001 — ghi rõ loại lỗi thật
        return {
            "width": None,
            "height": None,
            "channels": None,
            "decode_status": f"corrupt:{type(exc).__name__}",
            "perceptual_hash_ahash": None,
            "perceptual_hash_dhash": None,
        }


def build_inventory_v3(dataset_root: Path) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Inventory v3 — giống `build_inventory()` (v2) nhưng:

    * Giữ lại `source_partition` (tên nhóm chia tập gốc nếu dataset có
      'presplit', None nếu 'flat') — v2 tính ra giá trị này (biến
      `_group_name` trong `detect_class_layout()`) nhưng KHÔNG lưu vào
      inventory; v3 lưu lại để phục vụ Sec 3.
    * Tính thêm `perceptual_hash_dhash` (Sec 7).
    * Tính `source_group_id`, `source_group_method` (Sec 4, qua
      `assign_source_groups`).
    * Tính `is_exact_duplicate`, `selected_for_split`, `exclusion_reason`
      (Sec 5, qua `select_exact_duplicate_representatives`).

    Dùng `discover_dataset_root()` đã sửa Lỗi C để gọi `detect_class_layout`
    đúng tại package root (không bị tụt vào một partition con) — nhưng
    chính `build_inventory_v3` nhận `dataset_root` đã được xác định từ
    trước (không tự gọi `discover_dataset_root` ở đây, để giữ pure-function,
    tách biệt rõ "tìm root" và "xây inventory" như kiến trúc hiện có).
    """
    dataset_root = Path(dataset_root)
    layout = detect_class_layout(dataset_root)
    class_names = sorted({class_dir.name for _, class_dir in layout})
    class_to_index = {name: i for i, name in enumerate(class_names)}

    rows = []
    for group_name, class_dir in layout:
        class_name = class_dir.name
        image_files = sorted(
            f
            for f in class_dir.rglob("*")
            if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
        )
        for filepath in image_files:
            relative_path = str(filepath.relative_to(dataset_root))
            image_id = generate_image_id(relative_path)
            file_size_bytes = filepath.stat().st_size
            sha256 = compute_sha256(filepath)
            inspect = safe_open_and_inspect_v3(filepath)

            rows.append(
                {
                    "image_id": image_id,
                    "relative_path": relative_path,
                    "class_name": class_name,
                    "class_index": class_to_index[class_name],
                    "source_partition": group_name,
                    "file_extension": filepath.suffix.lower(),
                    "file_size_bytes": file_size_bytes,
                    "width": inspect["width"],
                    "height": inspect["height"],
                    "channels": inspect["channels"],
                    "decode_status": inspect["decode_status"],
                    "sha256": sha256,
                    "perceptual_hash": inspect["perceptual_hash_ahash"],
                    "perceptual_hash_dhash": inspect["perceptual_hash_dhash"],
                    "exact_duplicate_group": None,
                    "near_duplicate_candidate_group": None,
                }
            )

    if not rows:
        raise ValueError(
            f"detect_class_layout() không báo lỗi nhưng không tìm thấy ảnh "
            f"nào trong {dataset_root}. Không tự bịa dữ liệu — kiểm tra lại "
            f"bước tải/giải nén dataset."
        )

    df = pd.DataFrame(rows, columns=_INVENTORY_COLUMNS_V3_BASE)
    if df["image_id"].duplicated().any():
        dup_ids = df.loc[df["image_id"].duplicated(), "image_id"].tolist()
        raise AssertionError(
            f"image_id trùng lặp được phát hiện (không nên xảy ra với sha1 "
            f"của relative_path duy nhất): {dup_ids[:5]}..."
        )

    df = compute_exact_duplicate_groups(df)
    df = select_exact_duplicate_representatives(df)
    df = assign_source_groups(df)
    df = df[INVENTORY_COLUMNS_V3]
    return df, class_to_index


# -----------------------------------------------------------------------------
# Sec 6 — Split theo source_group_id + validation mở rộng
# -----------------------------------------------------------------------------


def validate_source_group_split(
    train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame
) -> dict:
    """Sec 6 — kiểm tra tường minh, từng cặp split, không có `source_group_id`
    chung. Trả về dict để ghi `source_group_split_validation.json`. KHÔNG
    raise — notebook tự quyết định dừng (assert) dựa trên `status` trong
    dict trả về, để vẫn xuất được file báo cáo dù FAIL (phục vụ chẩn đoán)."""
    sets = {
        "train": set(train_df["source_group_id"]) if len(train_df) else set(),
        "val": set(val_df["source_group_id"]) if len(val_df) else set(),
        "test": set(test_df["source_group_id"]) if len(test_df) else set(),
    }
    pairwise = {}
    all_pass = True
    for a, b in [("train", "val"), ("train", "test"), ("val", "test")]:
        overlap = sorted(sets[a] & sets[b])
        pairwise[f"{a}_vs_{b}"] = {
            "num_shared_source_groups": len(overlap),
            "shared_source_group_ids_sample": overlap[:20],
        }
        if overlap:
            all_pass = False
    return {
        "status": "PASS" if all_pass else "FAIL",
        "pairwise_source_group_overlap": pairwise,
        "num_source_groups_per_split": {k: len(v) for k, v in sets.items()},
    }


def build_source_group_distribution_by_split(
    train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame
) -> pd.DataFrame:
    """`source_group_distribution_by_split.csv` — mỗi dòng 1
    (source_group_id, class_name, split), số ảnh tương ứng."""
    frames = []
    for split_name, split_df in [("train", train_df), ("val", val_df), ("test", test_df)]:
        if split_df.empty:
            continue
        g = (
            split_df.groupby(["source_group_id", "class_name"])
            .size()
            .reset_index(name="num_images")
        )
        g["split"] = split_name
        frames.append(g)
    if not frames:
        return pd.DataFrame(columns=["source_group_id", "class_name", "num_images", "split"])
    return pd.concat(frames, ignore_index=True)


def validate_no_leakage_v3(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    class_mapping: Dict[str, int],
) -> dict:
    """Bản mở rộng của `validate_no_leakage()` (v2): thêm kiểm tra
    `source_group_id` không trùng giữa các split (Sec 6), bên cạnh toàn bộ
    assertion cũ (image_id, relative_path, sha256, exact_duplicate_group,
    decode_status, class_index, tổng tỉ lệ split). Raise AssertionError
    ngay khi phát hiện vi phạm đầu tiên — không tự "sửa" rồi tiếp tục."""
    base_report = validate_no_leakage(train_df, val_df, test_df, class_mapping)

    source_group_report = validate_source_group_split(train_df, val_df, test_df)
    if source_group_report["status"] != "PASS":
        raise AssertionError(
            f"LEAKAGE: source_group_id bắt chéo split — chi tiết: "
            f"{source_group_report['pairwise_source_group_overlap']}"
        )

    base_report["checks"].append("source_group_id không trùng giữa các split")
    base_report["source_group_split_validation"] = source_group_report
    return base_report


# -----------------------------------------------------------------------------
# Sec 7 — Near-duplicate: chỉ chẩn đoán, cùng lớp, không bắc cầu
# -----------------------------------------------------------------------------


def near_duplicate_candidates_v3(
    df: pd.DataFrame,
    hash_column: str = "perceptual_hash_dhash",
    hash_size: int = 8,
    hamming_threshold: int = 5,
    num_bands: int = 4,
    max_pairs_to_report: int = 5000,
    seed: int = 42,
) -> Tuple[pd.DataFrame, dict]:
    """Sec 7 — near-duplicate CHỈ mang tính chẩn đoán, KHÔNG bao giờ dùng để
    ràng buộc split, KHÔNG tự xoá ảnh, KHÔNG tự gộp bắc cầu thành "cụm".

    So với v2 (`near_duplicate_candidates` + `assign_near_duplicate_groups`,
    dùng aHash + union-find bắc cầu trên TOÀN BỘ dataset — đã xác nhận tạo
    ra 1 cụm 2.475 ảnh xuyên cả 10/10 lớp trên dataset thật, dấu hiệu rõ của
    false-positive hàng loạt, xem DECISION_LOG.md):

    1. Mỗi band-bucket được khoá THÊM theo `class_name` — về cấu trúc, hai
       ảnh khác lớp KHÔNG BAO GIỜ rơi vào cùng bucket, nên không thể trở
       thành candidate pair. Loại bỏ hoàn toàn rủi ro cặp xuyên lớp.
    2. Mặc định dùng dHash (`perceptual_hash_dhash`) thay vì aHash — bền
       hơn với thay đổi sáng/contrast (tham số `hash_column` có thể đổi
       sang pHash nếu cột đó được tính thêm).
    3. KHÔNG chạy union-find/gộp bắc cầu. Hàm này chỉ trả về danh sách cặp
       rời rạc (`candidates_df`) — không có khái niệm "cụm" near-duplicate
       nào được tạo ra hay gán vào inventory.

    Trả về (candidates_df, meta). `candidates_df` có thêm cột
    `source_partition_a/b`, `source_group_id_a/b` so với v2 (Sec 7 yêu cầu
    contact sheet hiển thị đủ filename/class/partition/source group)."""
    valid = df[df["decode_status"] == "ok"].copy()
    num_bits = hash_size * hash_size
    band_size = num_bits // num_bands

    buckets: Dict[Tuple[str, int, str], List[int]] = defaultdict(list)
    for idx, row in valid.iterrows():
        bits = _hex_hash_to_bitstring(row[hash_column], hash_size)
        for band_idx in range(num_bands):
            band_key = bits[band_idx * band_size : (band_idx + 1) * band_size]
            buckets[(row["class_name"], band_idx, band_key)].append(idx)

    candidate_pairs: Set[Tuple[int, int]] = set()
    for members in buckets.values():
        if len(members) < 2:
            continue
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                a, b = members[i], members[j]
                candidate_pairs.add((a, b) if a < b else (b, a))

    rows = []
    for a_idx, b_idx in candidate_pairs:
        row_a, row_b = valid.loc[a_idx], valid.loc[b_idx]
        if row_a["class_name"] != row_b["class_name"]:
            continue  # an toàn kép — không nên xảy ra vì band key đã gồm class_name
        if row_a["exact_duplicate_group"] == row_b["exact_duplicate_group"]:
            continue  # đã là exact duplicate, không cần báo lại
        dist = _hamming_distance_hex(row_a[hash_column], row_b[hash_column])
        if dist <= hamming_threshold:
            rows.append(
                {
                    "image_id_a": row_a["image_id"],
                    "image_id_b": row_b["image_id"],
                    "relative_path_a": row_a["relative_path"],
                    "relative_path_b": row_b["relative_path"],
                    "class_name_a": row_a["class_name"],
                    "class_name_b": row_b["class_name"],
                    "source_partition_a": row_a.get("source_partition"),
                    "source_partition_b": row_b.get("source_partition"),
                    "source_group_id_a": row_a.get("source_group_id"),
                    "source_group_id_b": row_b.get("source_group_id"),
                    "hamming_distance": dist,
                }
            )

    total_found = len(rows)
    sampled = False
    if total_found > max_pairs_to_report:
        rng = random.Random(seed)
        rows = rng.sample(rows, max_pairs_to_report)
        sampled = True

    columns = [
        "image_id_a", "image_id_b", "relative_path_a", "relative_path_b",
        "class_name_a", "class_name_b", "source_partition_a", "source_partition_b",
        "source_group_id_a", "source_group_id_b", "hamming_distance",
    ]
    candidates_df = pd.DataFrame(rows, columns=columns)
    candidates_df["sampled"] = sampled

    meta = {
        "algorithm": f"{hash_column} qua thư viện imagehash — CHỈ so sánh ảnh cùng class_name",
        "hash_size": hash_size,
        "hamming_threshold": hamming_threshold,
        "num_bands": num_bands,
        "total_candidate_pairs_found": total_found,
        "pairs_reported": len(rows),
        "sampled": sampled,
        "diagnostic_only": True,
        "used_to_constrain_split": False,
        "transitive_grouping_applied": False,
        "scope_note": (
            "So với v2: (1) bucket key có thêm class_name nên không còn "
            "candidate pair xuyên lớp; (2) không union-find/gộp bắc cầu — "
            "chỉ báo cáo từng cặp rời rạc, không tạo near_duplicate_candidate_group "
            "nào; (3) filename (qua source_group_id, xem Sec 4) là nguồn sự "
            "thật chính cho lineage trong dataset này, KHÔNG phải near-duplicate "
            "hash — near-duplicate hash chỉ để người xem chẩn đoán thủ công."
        ),
    }
    return candidates_df, meta


def enrich_near_duplicate_candidates_with_split(
    candidates_df: pd.DataFrame, split_lookup: Dict[str, str]
) -> pd.DataFrame:
    """Gắn thêm cột `split_a`, `split_b` vào `candidates_df` (Sec 7 — contact
    sheet phải hiển thị split sau khi chia). `split_lookup` là dict
    `{image_id: "train"/"val"/"test"}` xây từ ba manifest chính thức."""
    df = candidates_df.copy()
    df["split_a"] = df["image_id_a"].map(split_lookup)
    df["split_b"] = df["image_id_b"].map(split_lookup)
    return df


# -----------------------------------------------------------------------------
# Sec 8 — Bảng so sánh Image files / Unique SHA256 / Unique source groups
# -----------------------------------------------------------------------------


def build_source_group_class_comparison_table(
    df: pd.DataFrame, low_independent_source_ratio_threshold: float = 0.5
) -> pd.DataFrame:
    """Sec 8 — `Class | Image files | Unique SHA256 | Unique source groups`,
    kèm cờ cảnh báo nếu một lớp có tỉ lệ "nguồn độc lập / số ảnh" thấp bất
    thường (ngưỡng mặc định 0.5 — ngưỡng kỹ thuật tự đặt trước khi xem số
    liệu thật của lớp đó, tương tự tinh thần ngưỡng 5% ở
    00_governance/DECISION_LOG.md mục label conflict)."""
    rows = []
    for class_name, group in df.groupby("class_name"):
        n_files = len(group)
        n_sha256 = group["sha256"].nunique()
        n_source_groups = group["source_group_id"].nunique()
        ratio = (n_source_groups / n_files) if n_files else 0.0
        rows.append(
            {
                "class_name": class_name,
                "num_image_files": n_files,
                "num_unique_sha256": n_sha256,
                "num_unique_source_groups": n_source_groups,
                "source_group_to_file_ratio": round(ratio, 4),
                "warning_low_independent_sources": ratio < low_independent_source_ratio_threshold,
            }
        )
    return pd.DataFrame(rows).sort_values("class_name").reset_index(drop=True)


# -----------------------------------------------------------------------------
# Sec 6 (tiếp) — group_aware_stratified_split_v3: đơn vị = source_group_id
# -----------------------------------------------------------------------------


def detect_label_conflicts_v3(df: pd.DataFrame) -> Tuple[pd.DataFrame, Set[str]]:
    """Giống `detect_label_conflicts()` (v2) nhưng nhóm theo `source_group_id`
    thay vì `exact_duplicate_group` — vì đơn vị split chính thức ở v3 là
    source_group_id (Sec 6), conflict cần được phát hiện ở ĐÚNG đơn vị đó.
    Trên dataset Kaggle thật hiện tại, v2 đã xác nhận
    `num_label_conflict_groups: 0` ở mức exact_duplicate_group; hàm này kiểm
    tra lại độc lập ở mức source_group_id — KHÔNG giả định kết quả sẽ vẫn là
    0, để lộ ra nếu có conflict mới xuất hiện do gộp nhóm rộng hơn."""
    group_class_counts = df.groupby("source_group_id")["class_name"].nunique()
    conflict_groups = set(group_class_counts[group_class_counts > 1].index)

    conflicts_df = df[df["source_group_id"].isin(conflict_groups)].sort_values(
        ["source_group_id", "class_name", "relative_path"]
    )
    return conflicts_df, conflict_groups


def _build_split_groups_v3(
    df: pd.DataFrame, excluded_groups: Set[str]
) -> List[SplitGroup]:
    """Giống `_build_split_groups()` (v2) nhưng nhóm theo `source_group_id`
    (Sec 6) và CHỈ tính các ảnh `selected_for_split == True` (Sec 5 — loại
    bỏ ảnh exact-duplicate không phải đại diện và ảnh thuộc group xung đột
    nhãn trước khi tính kích thước group, để không double-count khi định cỡ
    tỉ lệ 70/15/15)."""
    eligible = df[
        (df["decode_status"] == "ok")
        & (df["selected_for_split"] == True)  # noqa: E712 — so sánh rõ ràng với cột boolean
        & (~df["source_group_id"].isin(excluded_groups))
    ]
    groups = []
    for gid, members in eligible.groupby("source_group_id"):
        class_names = members["class_name"].unique()
        assert len(class_names) == 1, (
            f"Group {gid} vẫn còn nhiều class_name sau khi loại conflict — "
            f"kiểm tra lại detect_label_conflicts_v3()."
        )
        groups.append(
            SplitGroup(
                group_id=gid,
                class_name=class_names[0],
                image_count=len(members),
                image_ids=members["image_id"].tolist(),
            )
        )
    return groups


def group_aware_stratified_split_v3(
    df: pd.DataFrame,
    train_ratio: float,
    val_ratio: float,
    test_ratio: float,
    seed: int,
    excluded_groups: Optional[Set[str]] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """Sec 6 — bản v3 của `group_aware_stratified_split()`: đơn vị không thể
    tách là `source_group_id` (lineage theo tên file — Sec 4), KHÔNG còn là
    `exact_duplicate_group` (chỉ SHA256). Đây CHÍNH là phần sửa Lỗi A —
    `exact_duplicate_group` không phát hiện được các biến thể augmentation
    của cùng ảnh gốc vì chúng có SHA256 khác nhau, nên v2 để chúng rơi tự do
    vào các split khác nhau (đã xác nhận thật trên artifact:
    `15f1e22a-9c70-4060-a275-fac10c196341___PSU_CG 2118.JPG` từng nằm ở cả
    train/val/test). Dùng `source_group_id` (gộp theo `class_name` +
    basename ảnh nguồn, xem `assign_source_groups`) loại bỏ hoàn toàn khả
    năng này — mọi biến thể của cùng một ảnh nguồn LUÔN về cùng một split.

    Thuật toán giống nguyên bản v2 (greedy theo deficit lớn nhất từng class,
    seed cố định) — chỉ đổi đơn vị nhóm và nguồn ảnh đầu vào (đã lọc
    `selected_for_split == True` trong `_build_split_groups_v3`, nên train/
    val/test_df trả về ở đây KHÔNG chứa ảnh exact-duplicate dư thừa — sửa
    luôn Lỗi D trong cùng một bước, vì cả hai lỗi cùng cần lọc trước khi
    chia).

    Trả về (train_df, val_df, test_df, split_report). Cột `split` không
    được giữ lại trong df trả về (giống v2), để tránh nhầm với cột thật
    trong manifest cuối — `notebooks/00_dataset_eda_v3.ipynb` tự gán lại tên
    split khi xuất `train_manifest.csv`/`val_manifest.csv`/`test_manifest.csv`.
    """
    excluded_groups = excluded_groups or set()
    groups = _build_split_groups_v3(df, excluded_groups)

    by_class: Dict[str, List[SplitGroup]] = defaultdict(list)
    for g in groups:
        by_class[g.class_name].append(g)

    assignment: Dict[str, str] = {}  # source_group_id -> "train"/"val"/"test"
    per_class_report = {}

    for class_name, class_groups in by_class.items():
        rng = random.Random(f"{seed}:{class_name}")
        shuffled = class_groups[:]
        rng.shuffle(shuffled)

        total_images = sum(g.image_count for g in shuffled)
        targets = {
            "train": train_ratio * total_images,
            "val": val_ratio * total_images,
            "test": test_ratio * total_images,
        }
        current = {"train": 0, "val": 0, "test": 0}

        for g in shuffled:
            deficits = {
                split: targets[split] - current[split] for split in ("train", "val", "test")
            }
            chosen = max(("train", "val", "test"), key=lambda s: (deficits[s], -("train", "val", "test").index(s)))
            assignment[g.group_id] = chosen
            current[chosen] += g.image_count

        actual_ratios = {
            split: (current[split] / total_images if total_images else 0.0)
            for split in ("train", "val", "test")
        }
        per_class_report[class_name] = {
            "total_images": total_images,
            "target_ratios": {"train": train_ratio, "val": val_ratio, "test": test_ratio},
            "actual_counts": current,
            "actual_ratios": actual_ratios,
        }

    df_eligible = df[
        (df["decode_status"] == "ok")
        & (df["selected_for_split"] == True)  # noqa: E712
        & (~df["source_group_id"].isin(excluded_groups))
    ].copy()
    df_eligible["split"] = df_eligible["source_group_id"].map(assignment)

    train_df = df_eligible[df_eligible["split"] == "train"].drop(columns=["split"])
    val_df = df_eligible[df_eligible["split"] == "val"].drop(columns=["split"])
    test_df = df_eligible[df_eligible["split"] == "test"].drop(columns=["split"])

    overall_total = len(df_eligible)
    num_excluded_due_to_dedup_or_conflict = len(
        df[
            (df["decode_status"] == "ok")
            & ((df["selected_for_split"] == False) | (df["source_group_id"].isin(excluded_groups)))  # noqa: E712
        ]
    )
    overall_report = {
        "train": {
            "count": len(train_df),
            "ratio_actual": len(train_df) / overall_total if overall_total else 0.0,
            "ratio_target": train_ratio,
        },
        "val": {
            "count": len(val_df),
            "ratio_actual": len(val_df) / overall_total if overall_total else 0.0,
            "ratio_target": val_ratio,
        },
        "test": {
            "count": len(test_df),
            "ratio_actual": len(test_df) / overall_total if overall_total else 0.0,
            "ratio_target": test_ratio,
        },
        "num_excluded_source_groups_due_to_label_conflict": len(excluded_groups),
        "num_images_excluded_due_to_non_representative_duplicate_or_conflict": num_excluded_due_to_dedup_or_conflict,
        "num_images_excluded_due_to_corrupt": len(df[df["decode_status"] != "ok"]),
    }

    split_report = {
        "algorithm": (
            "Group-aware greedy stratified split v3: source_group_id (lineage "
            "theo tên file, Sec 4) là đơn vị không thể tách — thay cho "
            "exact_duplicate_group (chỉ SHA256) ở v2. Chỉ tính ảnh "
            "selected_for_split == True (đã loại exact-duplicate không đại "
            "diện và group xung đột nhãn — Sec 5). Gán greedy theo deficit "
            "lớn nhất trong mỗi class, seed cố định để tái lập."
        ),
        "seed": seed,
        "overall": overall_report,
        "per_class": per_class_report,
        "fixes_applied": [
            "Loi A (source-lineage leakage): don vi split = source_group_id, "
            "khong con la exact_duplicate_group",
            "Loi D (exact duplicate trong evaluation): chi tinh anh "
            "selected_for_split == True truoc khi chia",
        ],
    }
    return train_df, val_df, test_df, split_report
