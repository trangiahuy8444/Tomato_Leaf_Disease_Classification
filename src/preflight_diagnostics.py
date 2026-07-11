"""preflight_diagnostics.py — PREFLIGHT_DIAGNOSTIC_ONLY K3 preprocessing checks.

Does not train models or produce scientific metrics.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import tensorflow as tf


def _tensor_stats(t: tf.Tensor) -> Dict[str, float]:
    t = tf.cast(t, tf.float32)
    return {
        "dtype": str(t.dtype.name),
        "min": float(tf.reduce_min(t).numpy()),
        "max": float(tf.reduce_max(t).numpy()),
        "mean": float(tf.reduce_mean(t).numpy()),
    }


def _has_rescaling_layer(model: tf.keras.Model) -> bool:
    for layer in model.layers:
        if isinstance(layer, tf.keras.layers.Rescaling):
            return True
        if hasattr(layer, "layers"):
            for sub in layer.layers:
                if isinstance(sub, tf.keras.layers.Rescaling):
                    return True
    return False


def diagnose_preprocessing(
    model_name: str,
    dataset_root: Path,
    manifest_dir: Path,
    batch_size: int = 4,
    n_rows: int = 8,
) -> Dict[str, Any]:
    """K3 diagnostic for one model — one batch, no training."""
    from src.data_pipeline import build_tf_dataset, load_manifest
    from src.model_builders import (
        build_custom_cnn,
        build_efficientnetb0_feature_extraction,
        build_mobilenetv2_feature_extraction,
    )

    rows = load_manifest(manifest_dir, "train")[:n_rows]
    preprocess_fn = None
    build_model = None

    if model_name == "custom_cnn":
        preprocess_fn = None
        build_model = build_custom_cnn
    elif model_name == "mobilenetv2":
        from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

        preprocess_fn = preprocess_input
        build_model = build_mobilenetv2_feature_extraction
    elif model_name == "efficientnetb0":
        from tensorflow.keras.applications.efficientnet import preprocess_input

        preprocess_fn = preprocess_input
        build_model = build_efficientnetb0_feature_extraction
    else:
        raise ValueError(f"Unknown model_name: {model_name!r}")

    # Decode-only batch (no preprocess_fn in dataset)
    decode_ds = build_tf_dataset(
        rows,
        dataset_root,
        batch_size=min(batch_size, len(rows)),
        preprocess_fn=None,
        augmentation_layer=None,
        shuffle=False,
    )
    raw_batch, _ = next(iter(decode_ds))
    after_decode = _tensor_stats(raw_batch)

    ds = build_tf_dataset(
        rows,
        dataset_root,
        batch_size=min(batch_size, len(rows)),
        preprocess_fn=preprocess_fn,
        augmentation_layer=None,
        shuffle=False,
    )
    batch, _ = next(iter(ds))
    after_pipeline = _tensor_stats(batch)

    model = build_model()
    has_rescaling = _has_rescaling_layer(model)

    verdict = "PASS"
    notes: List[str] = []

    if model_name == "custom_cnn":
        if not (0.0 <= after_decode["min"] <= after_decode["max"] <= 255.0):
            verdict = "FAIL"
            notes.append("decode range not in [0,255]")
        if not has_rescaling:
            verdict = "FAIL"
            notes.append("Custom CNN missing internal Rescaling layer")
    elif model_name == "mobilenetv2":
        if after_pipeline["min"] < -1.5 or after_pipeline["max"] > 1.5:
            verdict = "CONDITIONAL_PASS"
            notes.append("MobileNetV2 batch range outside typical [-1,1]")
    elif model_name == "efficientnetb0":
        if has_rescaling and preprocess_fn is not None:
            verdict = "CONDITIONAL_PASS"
            notes.append(
                "EfficientNet backbone has Rescaling AND pipeline uses preprocess_input — "
                "verify no double normalization on this TF version"
            )
        if after_pipeline["min"] < -3.0 or after_pipeline["max"] > 3.0:
            verdict = "CONDITIONAL_PASS"
            notes.append("EfficientNet batch range unusually wide")

    return {
        "model_name": model_name,
        "verdict": verdict,
        "notes": notes,
        "after_decode": after_decode,
        "after_pipeline_preprocess": after_pipeline,
        "model_has_rescaling_layer": has_rescaling,
        "pipeline_uses_preprocess_fn": preprocess_fn is not None,
    }
