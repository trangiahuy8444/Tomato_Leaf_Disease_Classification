"""evaluation_utils.py — Image-level and source-group-level evaluation.

Implements both evaluation levels required by EVALUATION_PROTOCOL_v1.md.

KHÔNG import TensorFlow / sklearn ở module level.

Level A: Image-level — each test image predicted independently.
Level B: Source-group-level — average predicted probabilities per source_group_id,
         then argmax. Primary aggregation: mean probability (not majority vote).
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Prediction generation
# ---------------------------------------------------------------------------

def predict_probabilities(
    model: "tf.keras.Model",
    dataset: "tf.data.Dataset",
    rows: List[Dict],
    class_names: List[str],
) -> Tuple[List[Dict], "np.ndarray"]:
    """Run model inference and return per-image prediction dicts plus raw probs.

    Args:
        model: Trained Keras model with softmax output.
        dataset: tf.data.Dataset yielding batches (no labels needed, but this
            function uses the paired rows list for metadata).
        rows: Manifest rows corresponding to the dataset (same order, no shuffle).
        class_names: Ordered list of class names (index = class_index).

    Returns:
        (predictions, probs_array):
            predictions: list of dicts with keys per EVALUATION_PROTOCOL §4
            probs_array: np.ndarray of shape (N, num_classes)
    """
    import numpy as np  # noqa: PLC0415

    all_probs = model.predict(dataset, verbose=0)
    predicted_indices = all_probs.argmax(axis=1)

    predictions = []
    for i, (row, pred_idx, probs) in enumerate(zip(rows, predicted_indices, all_probs)):
        true_idx = int(row["class_index"])
        prob_dict = {f"prob_{j}": float(probs[j]) for j in range(len(class_names))}
        pred_dict = {
            "image_id": row["image_id"],
            "relative_path": row["relative_path"],
            "class_name": row["class_name"],
            "class_index": true_idx,
            "source_group_id": row["source_group_id"],
            "true_label": class_names[true_idx],
            "true_label_index": true_idx,
            "predicted_label": class_names[int(pred_idx)],
            "predicted_label_index": int(pred_idx),
        }
        pred_dict.update(prob_dict)
        predictions.append(pred_dict)

    return predictions, all_probs


# ---------------------------------------------------------------------------
# Image-level metrics
# ---------------------------------------------------------------------------

def compute_image_level_metrics(
    predictions: List[Dict],
    class_names: List[str],
    model_name: str,
    seed: int,
    run_mode: str,
) -> Dict[str, Any]:
    """Compute image-level metrics using sklearn.

    Returns a dict with accuracy, macro/weighted P/R/F1, per-class metrics,
    and metadata fields.
    """
    from sklearn.metrics import (  # noqa: PLC0415
        accuracy_score,
        classification_report,
        confusion_matrix,
    )
    import numpy as np  # noqa: PLC0415

    y_true = [p["true_label_index"] for p in predictions]
    y_pred = [p["predicted_label_index"] for p in predictions]

    acc = float(accuracy_score(y_true, y_pred))
    report_dict = classification_report(
        y_true, y_pred,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred).tolist()

    metrics = {
        "evaluation_level": "image",
        "model_name": model_name,
        "seed": seed,
        "run_mode": run_mode,
        "not_for_reporting": run_mode == "smoke",
        "num_test_images": len(predictions),
        "accuracy": acc,
        "macro_precision": report_dict["macro avg"]["precision"],
        "macro_recall": report_dict["macro avg"]["recall"],
        "macro_f1": report_dict["macro avg"]["f1-score"],
        "weighted_precision": report_dict["weighted avg"]["precision"],
        "weighted_recall": report_dict["weighted avg"]["recall"],
        "weighted_f1": report_dict["weighted avg"]["f1-score"],
        "per_class": {
            cls: {
                "precision": report_dict[cls]["precision"],
                "recall": report_dict[cls]["recall"],
                "f1": report_dict[cls]["f1-score"],
                "support": report_dict[cls]["support"],
            }
            for cls in class_names
        },
        "confusion_matrix": cm,
    }
    return metrics


# ---------------------------------------------------------------------------
# Source-group-level aggregation and metrics
# ---------------------------------------------------------------------------

def aggregate_source_group_predictions(
    predictions: List[Dict],
    probs_array: "np.ndarray",
    class_names: List[str],
    model_name: str,
    seed: int,
    run_mode: str,
) -> Tuple[List[Dict], Dict[str, Any]]:
    """Aggregate per-image predictions to per-source-group predictions.

    Aggregation method: mean predicted probability (per EVALUATION_PROTOCOL §3).

    Args:
        predictions: Output of predict_probabilities().
        probs_array: Raw probability array (N, num_classes).
        class_names: Ordered class names.
        model_name: Model name string.
        seed: Training seed.
        run_mode: 'smoke' or 'full'.

    Returns:
        (sg_predictions, sg_metrics):
            sg_predictions: list of per-source-group prediction dicts
            sg_metrics: metrics dict

    Raises:
        ValueError: If any source group contains images with conflicting true labels.
    """
    import numpy as np  # noqa: PLC0415

    # Group by source_group_id
    groups: Dict[str, Dict] = {}
    group_probs: Dict[str, List] = defaultdict(list)
    group_true_labels: Dict[str, set] = defaultdict(set)

    for i, pred in enumerate(predictions):
        sgid = pred["source_group_id"]
        if sgid not in groups:
            groups[sgid] = {
                "source_group_id": sgid,
                "class_name": pred["class_name"],
                "true_label": pred["true_label"],
                "true_label_index": pred["true_label_index"],
            }
        group_probs[sgid].append(probs_array[i])
        group_true_labels[sgid].add(pred["true_label_index"])

    # Validate: each group must have exactly one true label
    multi_label_groups = [
        sgid for sgid, labels in group_true_labels.items() if len(labels) > 1
    ]
    if multi_label_groups:
        raise ValueError(
            f"Source group label conflict in {len(multi_label_groups)} groups: "
            f"{multi_label_groups[:5]}..."
        )

    # Compute aggregated predictions
    sg_predictions = []
    for sgid, group_info in groups.items():
        avg_probs = np.mean(group_probs[sgid], axis=0)
        pred_idx = int(avg_probs.argmax())
        sg_size = len(group_probs[sgid])

        row = {
            "source_group_id": sgid,
            "class_name": group_info["class_name"],
            "source_group_size": sg_size,
            "true_label": group_info["true_label"],
            "true_label_index": group_info["true_label_index"],
            "predicted_label": class_names[pred_idx],
            "predicted_label_index": pred_idx,
        }
        for j in range(len(class_names)):
            row[f"avg_prob_{j}"] = float(avg_probs[j])
        sg_predictions.append(row)

    sg_metrics = _compute_sg_metrics(
        sg_predictions,
        class_names,
        model_name,
        seed,
        run_mode,
        num_test_images=len(predictions),
    )

    assert sg_metrics["num_test_images"] == len(predictions), (
        f"num_test_images mismatch: {sg_metrics['num_test_images']} != {len(predictions)}"
    )
    assert sg_metrics["num_test_source_groups"] == len(sg_predictions), (
        f"num_test_source_groups mismatch: "
        f"{sg_metrics['num_test_source_groups']} != {len(sg_predictions)}"
    )
    sg_ids = [row["source_group_id"] for row in sg_predictions]
    assert len(sg_ids) == len(set(sg_ids)), "source_group_id must be unique in sg predictions"

    verify_source_group_probability_aggregation(
        predictions, sg_predictions, len(class_names)
    )

    return sg_predictions, sg_metrics


def verify_source_group_probability_aggregation(
    image_predictions: List[Dict],
    sg_predictions: List[Dict],
    num_classes: int,
    rtol: float = 1e-5,
    atol: float = 1e-8,
) -> None:
    """Independently verify avg_prob_* equals mean of image-level prob_* per group."""
    import numpy as np  # noqa: PLC0415
    import pandas as pd  # noqa: PLC0415

    if not image_predictions or not sg_predictions:
        return

    prob_cols = [f"prob_{j}" for j in range(num_classes)]
    image_df = pd.DataFrame(image_predictions)
    expected = image_df.groupby("source_group_id")[prob_cols].mean()

    for sg_row in sg_predictions:
        sgid = sg_row["source_group_id"]
        for j in range(num_classes):
            expected_val = float(expected.loc[sgid, f"prob_{j}"])
            actual_val = float(sg_row[f"avg_prob_{j}"])
            if not np.isclose(expected_val, actual_val, rtol=rtol, atol=atol):
                raise RuntimeError(
                    f"Source-group probability mismatch for {sgid!r}, class {j}: "
                    f"expected {expected_val}, got {actual_val}"
                )


def _compute_sg_metrics(
    sg_predictions: List[Dict],
    class_names: List[str],
    model_name: str,
    seed: int,
    run_mode: str,
    num_test_images: int,
) -> Dict[str, Any]:
    from sklearn.metrics import (  # noqa: PLC0415
        accuracy_score,
        classification_report,
        confusion_matrix,
    )

    y_true = [p["true_label_index"] for p in sg_predictions]
    y_pred = [p["predicted_label_index"] for p in sg_predictions]

    acc = float(accuracy_score(y_true, y_pred))
    report_dict = classification_report(
        y_true, y_pred,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred).tolist()

    metrics = {
        "evaluation_level": "source_group",
        "aggregation_method": "mean_probability",
        "model_name": model_name,
        "seed": seed,
        "run_mode": run_mode,
        "not_for_reporting": run_mode == "smoke",
        "num_test_images": num_test_images,
        "num_test_source_groups": len(sg_predictions),
        "accuracy": acc,
        "macro_precision": report_dict["macro avg"]["precision"],
        "macro_recall": report_dict["macro avg"]["recall"],
        "macro_f1": report_dict["macro avg"]["f1-score"],
        "weighted_precision": report_dict["weighted avg"]["precision"],
        "weighted_recall": report_dict["weighted avg"]["recall"],
        "weighted_f1": report_dict["weighted avg"]["f1-score"],
        "per_class": {
            cls: {
                "precision": report_dict[cls]["precision"],
                "recall": report_dict[cls]["recall"],
                "f1": report_dict[cls]["f1-score"],
                "support": report_dict[cls]["support"],
            }
            for cls in class_names
        },
        "confusion_matrix": cm,
    }
    return metrics


# ---------------------------------------------------------------------------
# Classification report CSV export
# ---------------------------------------------------------------------------

def export_classification_report_csv(
    metrics: Dict[str, Any],
    class_names: List[str],
    output_path: Path,
) -> None:
    """Write per-class metrics to a CSV file."""
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["class", "precision", "recall", "f1", "support"])
        writer.writeheader()
        for cls in class_names:
            pc = metrics["per_class"].get(cls, {})
            writer.writerow({
                "class": cls,
                "precision": pc.get("precision", 0.0),
                "recall": pc.get("recall", 0.0),
                "f1": pc.get("f1", 0.0),
                "support": pc.get("support", 0),
            })
    print(f"[evaluation_utils] Classification report saved to {output_path}")


# ---------------------------------------------------------------------------
# Confusion matrix export
# ---------------------------------------------------------------------------

def export_confusion_matrix(
    cm: List[List[int]],
    class_names: List[str],
    output_path: Path,
    title: str = "Confusion Matrix",
) -> None:
    """Export a confusion matrix as a PNG file.

    Requires matplotlib and seaborn. Safe to call only on Colab.
    """
    import matplotlib  # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    try:
        import seaborn as sns  # noqa: PLC0415
        use_seaborn = True
    except ImportError:
        use_seaborn = False

    cm_array = np.array(cm)
    fig, axes = plt.subplots(1, 2, figsize=(20, 8))

    # Absolute counts
    if use_seaborn:
        sns.heatmap(cm_array, annot=True, fmt="d", cmap="Blues",
                    xticklabels=class_names, yticklabels=class_names, ax=axes[0])
    else:
        axes[0].imshow(cm_array, cmap="Blues")
        axes[0].set_xticks(range(len(class_names)))
        axes[0].set_xticklabels(class_names, rotation=45, ha="right")
        axes[0].set_yticks(range(len(class_names)))
        axes[0].set_yticklabels(class_names)

    axes[0].set_title(f"{title}\n(Absolute counts)")
    axes[0].set_xlabel("Predicted")
    axes[0].set_ylabel("True")

    # Normalized
    row_sums = cm_array.sum(axis=1, keepdims=True)
    cm_norm = np.where(row_sums > 0, cm_array / row_sums, 0.0)
    if use_seaborn:
        sns.heatmap(cm_norm, annot=True, fmt=".2f", cmap="Blues",
                    xticklabels=class_names, yticklabels=class_names, ax=axes[1])
    else:
        axes[1].imshow(cm_norm, cmap="Blues")
        axes[1].set_xticks(range(len(class_names)))
        axes[1].set_xticklabels(class_names, rotation=45, ha="right")
        axes[1].set_yticks(range(len(class_names)))
        axes[1].set_yticklabels(class_names)

    axes[1].set_title(f"{title}\n(Normalized per true class)")
    axes[1].set_xlabel("Predicted")
    axes[1].set_ylabel("True")

    plt.tight_layout()
    fig.savefig(str(output_path), dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"[evaluation_utils] Confusion matrix saved to {output_path}")


# ---------------------------------------------------------------------------
# Prediction CSV export
# ---------------------------------------------------------------------------

def export_predictions_csv(
    predictions: List[Dict],
    class_names: List[str],
    output_path: Path,
    model_name: str,
    seed: int,
    run_mode: str,
    level: str,
) -> None:
    """Export prediction dicts to CSV with model/seed/run_mode columns added."""
    if not predictions:
        return

    enriched = []
    for p in predictions:
        row = dict(p)
        row["model_name"] = model_name
        row["seed"] = seed
        row["run_mode"] = run_mode
        enriched.append(row)

    all_keys = list(enriched[0].keys())

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=all_keys)
        writer.writeheader()
        writer.writerows(enriched)

    print(f"[evaluation_utils] {level} predictions saved to {output_path}")


# ---------------------------------------------------------------------------
# Training curves plot
# ---------------------------------------------------------------------------

def export_training_curves(
    history_path: Path,
    output_path: Path,
    title: str = "Training Curves",
) -> None:
    """Read training history CSV and plot loss + accuracy curves."""
    import matplotlib  # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: PLC0415
    import csv  # noqa: PLC0415

    epochs, train_loss, val_loss, train_acc, val_acc = [], [], [], [], []
    with open(history_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            epochs.append(int(row["epoch"]))
            train_loss.append(float(row.get("loss", 0)))
            val_loss.append(float(row.get("val_loss", 0)))
            train_acc.append(float(row.get("accuracy", row.get("acc", 0))))
            val_acc.append(float(row.get("val_accuracy", row.get("val_acc", 0))))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    ax1.plot(epochs, train_loss, label="Train loss")
    ax1.plot(epochs, val_loss, label="Val loss")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Loss")
    ax1.set_title(f"{title} — Loss")
    ax1.legend()

    ax2.plot(epochs, train_acc, label="Train acc")
    ax2.plot(epochs, val_acc, label="Val acc")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Accuracy")
    ax2.set_title(f"{title} — Accuracy")
    ax2.legend()

    plt.tight_layout()
    fig.savefig(str(output_path), dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"[evaluation_utils] Training curves saved to {output_path}")
