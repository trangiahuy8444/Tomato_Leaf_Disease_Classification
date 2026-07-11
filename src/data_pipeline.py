"""data_pipeline.py — Canonical manifest loading and TF dataset construction.

Loads the three canonical manifests (train/val/test) and builds
tf.data.Dataset pipelines with model-specific preprocessing and
training-only augmentation.

KHÔNG import TensorFlow ở module level — chỉ import bên trong hàm khi cần,
để module có thể được import và kiểm tra cú pháp trên máy local không có TF.

MANIFEST POLICY (00_governance/TRAINING_PROTOCOL_v1.md):
- Canonical manifests are frozen. Do not edit or regenerate.
- SHA256 of each manifest must be verified before training.
- Do not call train_test_split or create any other split.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Canonical manifest SHA256 registry
# ---------------------------------------------------------------------------

CANONICAL_RUN_ID = "v3_1_1_20260711T063751Z"

CANONICAL_MANIFEST_SHA256: Dict[str, str] = {
    "train_manifest.csv": "467174f686e52cc95c5c0521f0afbbeecfacf0b4d80d16294777bb5b189063a7",
    "val_manifest.csv": "d26eba25007962b266709c0ebd67808332ab801f5b3a98d9c172b16c1ccd5338",
    "test_manifest.csv": "b2522508995fb193c10744a1c0c8168f9d594f8ab9099c3e8ce0e251e2638538",
}

CANONICAL_MANIFEST_COUNTS: Dict[str, int] = {
    "train": 7596,
    "val": 1628,
    "test": 1629,
}

# Number of independent test source groups (required to report)
NUM_TEST_SOURCE_GROUPS = 1481


# ---------------------------------------------------------------------------
# Manifest loading and verification
# ---------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_manifest_sha256(manifest_dir: Path) -> None:
    """Verify SHA256 of all three manifests against canonical registry.

    Raises RuntimeError if any manifest is missing or has wrong SHA256.
    Must be called at notebook startup before any training or data loading.
    """
    errors: List[str] = []
    for fname, expected_sha256 in CANONICAL_MANIFEST_SHA256.items():
        fpath = manifest_dir / fname
        if not fpath.exists():
            errors.append(f"MISSING: {fname}")
            continue
        actual = _sha256_file(fpath)
        if actual != expected_sha256:
            errors.append(
                f"SHA256 MISMATCH: {fname}\n"
                f"  expected: {expected_sha256}\n"
                f"  actual:   {actual}"
            )
    if errors:
        raise RuntimeError(
            "Canonical manifest verification FAILED:\n" + "\n".join(errors)
        )
    print(f"[data_pipeline] All 3 manifests verified. Run ID: {CANONICAL_RUN_ID}")


def load_manifest(manifest_dir: Path, split: str) -> List[Dict]:
    """Load a manifest CSV and return list of row dicts.

    Args:
        manifest_dir: Path to the directory containing manifest CSVs.
        split: One of 'train', 'val', 'test'.

    Returns:
        List of row dicts with all manifest columns.
    """
    assert split in ("train", "val", "test"), f"Unknown split: {split!r}"
    path = manifest_dir / f"{split}_manifest.csv"
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    expected = CANONICAL_MANIFEST_COUNTS[split]
    if len(rows) != expected:
        raise RuntimeError(
            f"{split}_manifest.csv has {len(rows)} rows; expected {expected}."
        )
    return rows


def load_class_mapping(manifest_dir: Path) -> Dict[str, int]:
    """Load class_mapping.json -> {class_name: class_index}."""
    path = manifest_dir / "class_mapping.json"
    with open(path, encoding="utf-8") as f:
        mapping = json.load(f)
    return mapping


def get_class_names(class_mapping: Dict[str, int]) -> List[str]:
    """Return sorted class name list in index order."""
    return [k for k, _ in sorted(class_mapping.items(), key=lambda x: x[1])]


# ---------------------------------------------------------------------------
# TF Dataset construction
# ---------------------------------------------------------------------------

_AUTOTUNE = None  # set to tf.data.AUTOTUNE inside functions


def _get_autotune():
    import tensorflow as tf  # noqa: PLC0415
    global _AUTOTUNE
    if _AUTOTUNE is None:
        _AUTOTUNE = tf.data.AUTOTUNE
    return _AUTOTUNE


def _make_decode_fn(dataset_root: Path, image_size: Tuple[int, int] = (224, 224)):
    """Return a tf.function that loads and resizes an image from disk."""
    import tensorflow as tf  # noqa: PLC0415
    dataset_root_str = str(dataset_root)
    h, w = image_size

    @tf.function
    def decode_img(relative_path: tf.Tensor, label: tf.Tensor):
        full_path = tf.strings.join([dataset_root_str, "/", relative_path])
        raw = tf.io.read_file(full_path)
        img = tf.image.decode_jpeg(raw, channels=3)
        img = tf.image.resize(img, [h, w])
        img = tf.cast(img, tf.float32)
        return img, label

    return decode_img


def _make_preprocess_fn(preprocess_fn):
    """Wrap a Keras preprocess_input function as a map function."""
    import tensorflow as tf  # noqa: PLC0415

    @tf.function
    def apply_preprocess(img: tf.Tensor, label: tf.Tensor):
        img = preprocess_fn(img)
        return img, label

    return apply_preprocess


def _make_augmentation_fn():
    """Return a tf.function applying the canonical augmentation policy.

    Augmentation (TRAINING_PROTOCOL_v1.md §6):
    - Horizontal flip
    - Rotation ±10°
    - Width/height translation ±5%
    - Zoom ±10%
    - Contrast adjustment ±10%
    """
    import tensorflow as tf  # noqa: PLC0415

    @tf.function
    def augment(img: tf.Tensor, label: tf.Tensor):
        # Horizontal flip
        img = tf.image.random_flip_left_right(img)
        # Random brightness/contrast proxy for ±10% contrast
        img = tf.image.random_contrast(img, lower=0.9, upper=1.1)
        # Rotation and translation via random_crop + pad approach using keras layers
        # Apply via tf.keras.layers in a stateless call
        img = _apply_spatial_aug(img)
        return img, label

    return augment


@staticmethod  # type: ignore[misc]
def _apply_spatial_aug_stub(img):
    """Placeholder; actual implementation uses keras layers built at dataset time."""
    return img


def build_augmentation_layer():
    """Build a Keras Sequential augmentation layer for training.

    Returns a tf.keras.Sequential model that applies the canonical augmentation.
    This is called once and applied via .map() on the training dataset.
    """
    import tensorflow as tf  # noqa: PLC0415

    augmentation = tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(factor=10 / 360),      # ±10 degrees
        tf.keras.layers.RandomTranslation(
            height_factor=0.05, width_factor=0.05             # ±5%
        ),
        tf.keras.layers.RandomZoom(height_factor=0.10),       # ±10%
        tf.keras.layers.RandomContrast(factor=0.10),          # ±10%
    ], name="canonical_augmentation")
    return augmentation


def build_tf_dataset(
    rows: List[Dict],
    dataset_root: Path,
    batch_size: int,
    preprocess_fn,
    augmentation_layer=None,
    shuffle: bool = False,
    seed: int = 42,
    image_size: Tuple[int, int] = (224, 224),
    prefetch: bool = True,
) -> "tf.data.Dataset":
    """Build a tf.data.Dataset from a manifest row list.

    Args:
        rows: Rows from load_manifest().
        dataset_root: Root directory of the raw dataset (parent of train/val dirs).
        batch_size: Batch size.
        preprocess_fn: Model-specific preprocessing (e.g. tf.keras.applications.mobilenet_v2.preprocess_input).
            Applied AFTER resize, BEFORE augmentation. Pass None for no preprocessing
            (raw [0,255] float32 will be used — rescale inside model in that case).
        augmentation_layer: Keras augmentation Sequential layer. Applied only when
            not None (training split). None for validation and test.
        shuffle: Whether to shuffle the dataset (True for training).
        seed: Random seed for shuffle.
        image_size: Target (height, width) for resizing.
        prefetch: Whether to add .prefetch(AUTOTUNE).

    Returns:
        tf.data.Dataset yielding (image_tensor, label_tensor) batches.
    """
    import tensorflow as tf  # noqa: PLC0415

    paths = [r["relative_path"] for r in rows]
    labels = [int(r["class_index"]) for r in rows]

    ds = tf.data.Dataset.from_tensor_slices((paths, labels))

    if shuffle:
        ds = ds.shuffle(buffer_size=len(paths), seed=seed, reshuffle_each_iteration=True)

    decode_fn = _make_decode_fn(dataset_root, image_size=image_size)
    ds = ds.map(decode_fn, num_parallel_calls=_get_autotune())

    if preprocess_fn is not None:
        pp_fn = _make_preprocess_fn(preprocess_fn)
        ds = ds.map(pp_fn, num_parallel_calls=_get_autotune())

    ds = ds.batch(batch_size)

    if augmentation_layer is not None:
        ds = ds.map(
            lambda x, y: (augmentation_layer(x, training=True), y),
            num_parallel_calls=_get_autotune(),
        )

    if prefetch:
        ds = ds.prefetch(_get_autotune())

    return ds


def build_smoke_subset(
    rows: List[Dict],
    n: int,
    seed: int = 42,
) -> List[Dict]:
    """Return a deterministic stratified subset of rows for smoke testing.

    Legacy image-level sampling — used for train/val smoke subsets only.
    Test smoke subsets must use ``build_smoke_test_subset_by_source_groups``.
    """
    import random as _random

    rng = _random.Random(seed)
    from collections import defaultdict

    by_class: Dict[str, List] = defaultdict(list)
    for r in rows:
        by_class[r["class_name"]].append(r)

    per_class = max(1, n // len(by_class))
    result = []
    for cls_rows in by_class.values():
        sampled = rng.sample(cls_rows, min(per_class, len(cls_rows)))
        result.extend(sampled)
    rng.shuffle(result)
    return result


MOSAIC_VIRUS_CLASS = "Tomato___Tomato_mosaic_virus"


def build_smoke_test_subset_by_source_groups(
    rows: List[Dict],
    target_source_groups: int = 20,
    seed: int = 42,
    prefer_multi_image_class: str = MOSAIC_VIRUS_CLASS,
) -> List[Dict]:
    """Select source groups and return ALL images belonging to those groups.

    Smoke test policy (Phase 3B.2):
    1. Pick a small balanced set of ``source_group_id`` values.
    2. Include every image from each selected group (no within-group truncation).
    3. Prefer at least one multi-image group from ``prefer_multi_image_class``.
    """
    import random as _random
    from collections import defaultdict

    rng = _random.Random(seed)

    by_sg: Dict[str, List[Dict]] = defaultdict(list)
    for row in rows:
        by_sg[row["source_group_id"]].append(row)

    sg_meta: Dict[str, Dict] = {}
    for sgid, imgs in by_sg.items():
        classes = {img["class_name"] for img in imgs}
        if len(classes) != 1:
            raise ValueError(
                f"Source group {sgid!r} spans multiple classes: {sorted(classes)}"
            )
        sg_meta[sgid] = {
            "class_name": next(iter(classes)),
            "size": len(imgs),
            "rows": imgs,
        }

    by_class: Dict[str, List[str]] = defaultdict(list)
    for sgid, meta in sg_meta.items():
        by_class[meta["class_name"]].append(sgid)

    selected: set = set()

    preferred_multi = [
        sgid
        for sgid in by_class.get(prefer_multi_image_class, [])
        if sg_meta[sgid]["size"] > 1
    ]
    if preferred_multi:
        selected.add(rng.choice(preferred_multi))
    else:
        any_multi = [sgid for sgid, meta in sg_meta.items() if meta["size"] > 1]
        if any_multi:
            selected.add(rng.choice(any_multi))

    per_class = max(1, target_source_groups // max(len(by_class), 1))
    for class_name in sorted(by_class):
        candidates = list(by_class[class_name])
        rng.shuffle(candidates)
        added = 0
        for sgid in candidates:
            if sgid in selected:
                continue
            selected.add(sgid)
            added += 1
            if added >= per_class or len(selected) >= target_source_groups:
                break
        if len(selected) >= target_source_groups:
            break

    if not selected:
        raise RuntimeError("Smoke test subset selection produced zero source groups.")

    result: List[Dict] = []
    for sgid in sorted(selected):
        result.extend(sg_meta[sgid]["rows"])
    return result


def validate_smoke_test_has_multi_image_group(rows: List[Dict]) -> None:
    """Raise if the smoke test subset lacks any multi-image source group."""
    from collections import Counter

    group_sizes = Counter(row["source_group_id"] for row in rows)
    if max(group_sizes.values()) <= 1:
        raise RuntimeError(
            "Smoke evaluation did not include a multi-image source group."
        )
