"""training_utils.py — Training callbacks, seed setup, and training loop utilities.

KHÔNG import TensorFlow ở module level.
"""

from __future__ import annotations

import json
import os
import random
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Seed setup
# ---------------------------------------------------------------------------

def set_global_seed(seed: int) -> None:
    """Set random seed for Python, NumPy, and TensorFlow (when available).

    Must be called before model construction and before dataset shuffling.
    """
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    try:
        import numpy as np  # noqa: PLC0415
        np.random.seed(seed)
    except ImportError:
        pass
    try:
        import tensorflow as tf  # noqa: PLC0415
        tf.random.set_seed(seed)
    except ImportError:
        pass
    print(f"[training_utils] Global seed set to {seed}")


# ---------------------------------------------------------------------------
# Preregistered protocol constants (TRAINING_PROTOCOL_v1.md §8)
# ---------------------------------------------------------------------------

REGISTERED_EARLY_STOPPING_PATIENCE = 10


# ---------------------------------------------------------------------------
# Callback builders
# ---------------------------------------------------------------------------

def build_callbacks(
    checkpoint_dir: Path,
    run_log_path: Path,
    monitor: str = "val_loss",
    early_stopping_patience: int = REGISTERED_EARLY_STOPPING_PATIENCE,
    reduce_lr_patience: int = 5,
    reduce_lr_factor: float = 0.5,
    min_lr: float = 1e-7,
) -> List["tf.keras.callbacks.Callback"]:
    """Build the standard callback list.

    Callbacks:
    - ModelCheckpoint: saves best model (minimum val_loss)
    - EarlyStopping: stops training when val_loss stops improving
    - ReduceLROnPlateau: reduces LR on val_loss plateau
    - CSVLogger: logs training history to CSV

    Args:
        checkpoint_dir: Directory to save the best checkpoint.
        run_log_path: Path to training_history.csv.
        monitor: Metric to monitor (default: val_loss per TRAINING_PROTOCOL).
        early_stopping_patience: Patience for EarlyStopping (default: 10 per protocol).
        reduce_lr_patience: Patience for ReduceLROnPlateau (default: 5).
        reduce_lr_factor: Factor for LR reduction (default: 0.5).
        min_lr: Minimum learning rate floor (default: 1e-7).
    """
    import tensorflow as tf  # noqa: PLC0415

    checkpoint_dir = Path(checkpoint_dir)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    checkpoint_cb = tf.keras.callbacks.ModelCheckpoint(
        filepath=str(checkpoint_dir / "best_model.keras"),
        monitor=monitor,
        mode="min",
        save_best_only=True,
        save_weights_only=False,
        verbose=1,
    )

    early_stopping_cb = tf.keras.callbacks.EarlyStopping(
        monitor=monitor,
        mode="min",
        patience=early_stopping_patience,
        restore_best_weights=True,
        verbose=1,
    )

    reduce_lr_cb = tf.keras.callbacks.ReduceLROnPlateau(
        monitor=monitor,
        mode="min",
        factor=reduce_lr_factor,
        patience=reduce_lr_patience,
        min_lr=min_lr,
        verbose=1,
    )

    csv_logger_cb = tf.keras.callbacks.CSVLogger(
        str(run_log_path),
        append=False,
    )

    return [checkpoint_cb, early_stopping_cb, reduce_lr_cb, csv_logger_cb]


# ---------------------------------------------------------------------------
# Training runner
# ---------------------------------------------------------------------------

def run_training_stage(
    model: "tf.keras.Model",
    train_ds: "tf.data.Dataset",
    val_ds: "tf.data.Dataset",
    callbacks: List["tf.keras.callbacks.Callback"],
    epochs: int,
    stage_name: str = "stage1",
) -> Dict[str, Any]:
    """Run model.fit() and return a timing/result dict.

    Args:
        model: Compiled Keras model.
        train_ds: Training dataset.
        val_ds: Validation dataset.
        callbacks: Callback list from build_callbacks().
        epochs: Maximum number of epochs.
        stage_name: Label for logging (e.g., 'stage1', 'finetune').

    Returns:
        Dict with keys: stage, epochs_run, best_val_loss, elapsed_seconds, history_keys.
    """
    t0 = time.time()
    print(f"[training_utils] Starting {stage_name} (max {epochs} epochs)...")
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs,
        callbacks=callbacks,
        verbose=1,
    )
    elapsed = time.time() - t0
    best_val_loss = min(history.history.get("val_loss", [float("inf")]))
    print(
        f"[training_utils] {stage_name} done: "
        f"{len(history.epoch)} epochs, best_val_loss={best_val_loss:.4f}, "
        f"elapsed={elapsed:.1f}s"
    )
    return {
        "stage": stage_name,
        "epochs_run": len(history.epoch),
        "best_val_loss": float(best_val_loss),
        "elapsed_seconds": round(elapsed, 1),
        "history_keys": list(history.history.keys()),
        "history": history.history,
    }


def load_best_checkpoint(model: "tf.keras.Model", checkpoint_dir: Path) -> None:
    """Load the best checkpoint into the model in-place.

    Raises FileNotFoundError if the checkpoint does not exist.
    """
    import tensorflow as tf  # noqa: PLC0415

    checkpoint_path = Path(checkpoint_dir) / "best_model.keras"
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Best checkpoint not found: {checkpoint_path}")
    best = tf.keras.models.load_model(str(checkpoint_path))
    model.set_weights(best.get_weights())
    print(f"[training_utils] Loaded best checkpoint from {checkpoint_path}")


def select_global_best_checkpoint_stage(
    stage1_best_val_loss: float,
    finetune_best_val_loss: float,
) -> tuple:
    """Return (selected_stage, global_best_val_loss) across two training stages."""
    if finetune_best_val_loss < stage1_best_val_loss:
        return "finetune", finetune_best_val_loss
    return "stage1", stage1_best_val_loss


class StageCheckpointManager:
    """Track per-stage checkpoints and select the global best across stages."""

    def __init__(self, run_dir: Path) -> None:
        self.run_dir = Path(run_dir)
        self.stage1_dir = self.run_dir / "checkpoints" / "stage1"
        self.finetune_dir = self.run_dir / "checkpoints" / "finetune"
        self.global_dir = self.run_dir / "best_checkpoint"
        self.stage1_best_val_loss = float("inf")
        self.finetune_best_val_loss = float("inf")

    def checkpoint_dir_for_stage(self, stage_name: str) -> Path:
        if stage_name == "stage1":
            return self.stage1_dir
        if stage_name == "finetune":
            return self.finetune_dir
        raise ValueError(f"Unknown stage_name: {stage_name!r}")

    def build_callbacks(
        self,
        stage_name: str,
        config: Dict[str, Any],
    ) -> List["tf.keras.callbacks.Callback"]:
        history_name = (
            "training_history.csv"
            if stage_name == "stage1"
            else "training_history_finetune.csv"
        )
        return build_callbacks(
            checkpoint_dir=self.checkpoint_dir_for_stage(stage_name),
            run_log_path=self.run_dir / history_name,
            monitor=config["checkpoint_monitor"],
            early_stopping_patience=config["early_stopping_patience"],
            reduce_lr_patience=config["reduce_lr_patience"],
        )

    def record_stage_result(self, stage_name: str, best_val_loss: float) -> None:
        if stage_name == "stage1":
            self.stage1_best_val_loss = float(best_val_loss)
        elif stage_name == "finetune":
            self.finetune_best_val_loss = float(best_val_loss)
        else:
            raise ValueError(f"Unknown stage_name: {stage_name!r}")

    def finalize_global_checkpoint(self, two_stage: bool = True) -> Dict[str, Any]:
        """Copy the globally best stage checkpoint to best_checkpoint/best_model.keras."""
        import shutil

        self.global_dir.mkdir(parents=True, exist_ok=True)
        stage1_ckpt = self.stage1_dir / "best_model.keras"
        if not stage1_ckpt.exists():
            raise FileNotFoundError(f"Missing stage1 checkpoint: {stage1_ckpt}")

        if two_stage:
            finetune_ckpt = self.finetune_dir / "best_model.keras"
            if not finetune_ckpt.exists():
                raise FileNotFoundError(f"Missing finetune checkpoint: {finetune_ckpt}")
            selected, best_loss = select_global_best_checkpoint_stage(
                self.stage1_best_val_loss,
                self.finetune_best_val_loss,
            )
            source = finetune_ckpt if selected == "finetune" else stage1_ckpt
            result = {
                "selected_stage": selected,
                "global_best_val_loss": best_loss,
                "stage1_best_val_loss": self.stage1_best_val_loss,
                "finetune_best_val_loss": self.finetune_best_val_loss,
            }
        else:
            selected = "stage1"
            best_loss = self.stage1_best_val_loss
            source = stage1_ckpt
            result = {
                "selected_stage": selected,
                "global_best_val_loss": best_loss,
                "stage1_best_val_loss": self.stage1_best_val_loss,
                "finetune_best_val_loss": None,
            }

        dest = self.global_dir / "best_model.keras"
        shutil.copy2(source, dest)
        result["global_checkpoint_path"] = str(dest)
        result["source_checkpoint_path"] = str(source)
        print(
            f"[training_utils] Global best checkpoint: stage={selected}, "
            f"val_loss={best_loss:.4f}"
        )
        return result


def export_training_history(
    history_dict: Dict[str, List],
    output_path: Path,
) -> None:
    """Write training history dict to a CSV file."""
    import csv  # noqa: PLC0415

    if not history_dict:
        return
    keys = list(history_dict.keys())
    n_epochs = len(history_dict[keys[0]])

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["epoch"] + keys)
        writer.writeheader()
        for i in range(n_epochs):
            row = {"epoch": i + 1}
            for k in keys:
                row[k] = history_dict[k][i]
            writer.writerow(row)
    print(f"[training_utils] Training history saved to {output_path}")


# ---------------------------------------------------------------------------
# Training configuration (stage-specific, preregistered)
# ---------------------------------------------------------------------------

_AUGMENTATION_POLICY = [
    "horizontal_flip",
    "rotation_10deg",
    "translation_5pct",
    "zoom_10pct",
    "contrast_10pct",
]


def build_training_config(
    *,
    model_name: str,
    run_mode: str,
    seed: int,
    batch_size: int,
    num_classes: int,
    image_size: tuple,
    canonical_run_id: str,
    early_stopping_patience: int = REGISTERED_EARLY_STOPPING_PATIENCE,
    reduce_lr_patience: int = 5,
) -> Dict[str, Any]:
    """Build stage-specific training config per TRAINING_PROTOCOL_v1.md.

    Smoke mode uses 1–2 epochs per stage. Full mode uses preregistered budgets.
    """
    smoke = run_mode == "smoke"
    base = {
        "model_name": model_name,
        "seed": seed,
        "run_mode": run_mode,
        "batch_size": batch_size,
        "num_classes": num_classes,
        "image_size": list(image_size),
        "canonical_run_id": canonical_run_id,
        "augmentation": list(_AUGMENTATION_POLICY),
        "class_weighting": "none",
        "checkpoint_monitor": "val_loss",
        "early_stopping_monitor": "val_loss",
        "early_stopping_patience": early_stopping_patience,
        "reduce_lr_patience": reduce_lr_patience,
    }

    if model_name == "custom_cnn":
        base.update(
            {
                "stage1_epochs_max": 2 if smoke else 80,
                "stage1_learning_rate": 1e-3,
                "pretrained_weights": None,
            }
        )
        return base

    if model_name == "mobilenetv2":
        base.update(
            {
                "stage1_epochs_max": 2 if smoke else 30,
                "finetune_epochs_max": 2 if smoke else 30,
                "stage1_learning_rate": 1e-3,
                "finetune_learning_rate": 1e-5,
                "fine_tune_at": 50,
                "pretrained_weights": "imagenet",
            }
        )
        return base

    if model_name == "efficientnetb0":
        base.update(
            {
                "stage1_epochs_max": 2 if smoke else 30,
                "finetune_epochs_max": 2 if smoke else 30,
                "stage1_learning_rate": 1e-3,
                "finetune_learning_rate": 1e-5,
                "fine_tune_at": "all",
                "pretrained_weights": "imagenet",
            }
        )
        return base

    raise ValueError(f"Unknown model_name: {model_name!r}")


def prepare_run_data_splits(
    train_rows: List[Dict],
    val_rows: List[Dict],
    test_rows: List[Dict],
    run_mode: str,
    seed: int,
    smoke_train_n: int = 200,
    smoke_val_n: int = 50,
    smoke_test_source_groups: int = 20,
) -> tuple:
    """Return (train, val, test) rows for the requested run mode."""
    if run_mode == "smoke":
        from src.data_pipeline import (  # noqa: PLC0415
            build_smoke_subset,
            build_smoke_test_subset_by_source_groups,
            validate_smoke_test_has_multi_image_group,
        )

        _train = build_smoke_subset(train_rows, n=smoke_train_n, seed=seed)
        _val = build_smoke_subset(val_rows, n=smoke_val_n, seed=seed)
        _test = build_smoke_test_subset_by_source_groups(
            test_rows,
            target_source_groups=smoke_test_source_groups,
            seed=seed,
        )
        validate_smoke_test_has_multi_image_group(_test)
        return _train, _val, _test

    return train_rows, val_rows, test_rows


# ---------------------------------------------------------------------------
# Environment capture — canonical API lives in src.reproducibility
# ---------------------------------------------------------------------------

from src.reproducibility import capture_environment  # noqa: E402, F401
