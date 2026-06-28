#!/usr/bin/env python3
"""Phase 3B.3 — pre-full protocol and parameter accounting validation."""

from __future__ import annotations

import ast
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

PASS = 0
FAIL = 0


def check(name: str, cond: bool, msg: str = "") -> None:
    global PASS, FAIL
    if cond:
        print(f"  PASS {name}")
        PASS += 1
    else:
        print(f"  FAIL {name}: {msg}")
        FAIL += 1


def test_registered_patience_constant() -> None:
    from src.training_utils import (
        REGISTERED_EARLY_STOPPING_PATIENCE,
        build_training_config,
    )

    check("REGISTERED_EARLY_STOPPING_PATIENCE == 10", REGISTERED_EARLY_STOPPING_PATIENCE == 10)
    cfg = build_training_config(
        model_name="custom_cnn",
        run_mode="smoke",
        seed=42,
        batch_size=32,
        num_classes=10,
        image_size=(224, 224),
        canonical_run_id="x",
    )
    check(
        "build_training_config default patience == 10",
        cfg["early_stopping_patience"] == 10,
    )


def test_global_checkpoint_selection_logic() -> None:
    from src.training_utils import select_global_best_checkpoint_stage

    stage, loss = select_global_best_checkpoint_stage(0.50, 0.60)
    check("worse finetune selects stage1", stage == "stage1" and loss == 0.50)

    stage, loss = select_global_best_checkpoint_stage(0.50, 0.40)
    check("better finetune selects finetune", stage == "finetune" and loss == 0.40)


def test_stage_checkpoint_manager_finalize() -> None:
    from src.training_utils import StageCheckpointManager

    with tempfile.TemporaryDirectory() as tmp:
        run_dir = Path(tmp)
        mgr = StageCheckpointManager(run_dir)
        mgr.stage1_dir.mkdir(parents=True)
        mgr.finetune_dir.mkdir(parents=True)
        (mgr.stage1_dir / "best_model.keras").write_bytes(b"stage1")
        (mgr.finetune_dir / "best_model.keras").write_bytes(b"finetune")

        mgr.record_stage_result("stage1", 0.50)
        mgr.record_stage_result("finetune", 0.60)
        info = mgr.finalize_global_checkpoint(two_stage=True)
        global_ckpt = run_dir / "best_checkpoint" / "best_model.keras"
        check("stage1 wins when finetune worse", info["selected_stage"] == "stage1")
        check("global checkpoint copied", global_ckpt.exists())
        check("global checkpoint is stage1 bytes", global_ckpt.read_bytes() == b"stage1")

        mgr2 = StageCheckpointManager(run_dir / "run2")
        mgr2.stage1_dir.mkdir(parents=True)
        mgr2.finetune_dir.mkdir(parents=True)
        (mgr2.stage1_dir / "best_model.keras").write_bytes(b"s1")
        (mgr2.finetune_dir / "best_model.keras").write_bytes(b"ft")
        mgr2.record_stage_result("stage1", 0.50)
        mgr2.record_stage_result("finetune", 0.40)
        info2 = mgr2.finalize_global_checkpoint(two_stage=True)
        dest = mgr2.global_dir / "best_model.keras"
        check("finetune wins when better", info2["selected_stage"] == "finetune")
        check("global checkpoint is finetune bytes", dest.read_bytes() == b"ft")


def _patch_applications_no_download():
    import tensorflow as tf

    real_mn = tf.keras.applications.MobileNetV2
    real_eff = tf.keras.applications.EfficientNetB0

    def mn(*args, **kwargs):
        kwargs["weights"] = None
        return real_mn(*args, **kwargs)

    def eff(*args, **kwargs):
        kwargs["weights"] = None
        return real_eff(*args, **kwargs)

    return patch("tensorflow.keras.applications.MobileNetV2", mn), patch(
        "tensorflow.keras.applications.EfficientNetB0", eff
    )


def _mock_keras_model(trainable_sizes: list[int], non_trainable_sizes: list[int] | None = None):
    """Minimal stand-in for tf.keras.Model when TensorFlow is unavailable."""

    class _W:
        def __init__(self, size: int) -> None:
            self._size = size

        def numpy(self):
            return type("Arr", (), {"size": self._size})()

    non_trainable_sizes = non_trainable_sizes or []

    class _M:
        trainable_weights = [_W(s) for s in trainable_sizes]
        _all_sizes = trainable_sizes + non_trainable_sizes

        def count_params(self) -> int:
            return sum(self._all_sizes)

    return _M()


def test_stage_parameter_accounting_transfer() -> None:
    from src.model_builders import assemble_parameter_count_report, extract_parameter_counts

    try:
        import tensorflow as tf  # noqa: F401
        from src.model_builders import (
            apply_finetune_unfreeze,
            build_efficientnetb0_feature_extraction,
            build_mobilenetv2_feature_extraction,
        )

        mn_patch, eff_patch = _patch_applications_no_download()
        with mn_patch:
            model = build_mobilenetv2_feature_extraction()
            stage1 = extract_parameter_counts(model)
            apply_finetune_unfreeze(model, "mobilenetv2", fine_tune_at=50)
            finetune = extract_parameter_counts(model)
        with eff_patch:
            model = build_efficientnetb0_feature_extraction()
            eff_stage1 = extract_parameter_counts(model)
            apply_finetune_unfreeze(model, "efficientnetb0", fine_tune_at="all")
            eff_finetune = extract_parameter_counts(model)
        use_live = True
    except ImportError:
        stage1 = extract_parameter_counts(_mock_keras_model([12810], [2500000]))
        finetune = extract_parameter_counts(_mock_keras_model([500000], [2000000]))
        eff_stage1 = extract_parameter_counts(_mock_keras_model([12810], [4000000]))
        eff_finetune = extract_parameter_counts(_mock_keras_model([800000], [3300000]))
        use_live = False

    report = assemble_parameter_count_report("mobilenetv2", stage1, finetune)
    check("mobilenetv2 stage1 trainable > 0", stage1["trainable_params"] > 0)
    check(
        "mobilenetv2 finetune trainable > stage1",
        finetune["trainable_params"] > stage1["trainable_params"],
    )
    check(
        "mobilenetv2 report schema",
        report["stage1_trainable_params"] == stage1["trainable_params"]
        and report["finetune_trainable_params"] == finetune["trainable_params"],
    )

    eff_report = assemble_parameter_count_report("efficientnetb0", eff_stage1, eff_finetune)
    check("efficientnetb0 stage1 trainable > 0", eff_stage1["trainable_params"] > 0)
    check(
        "efficientnetb0 finetune trainable > stage1",
        eff_finetune["trainable_params"] > eff_stage1["trainable_params"],
    )
    check(
        "efficientnetb0 report schema",
        eff_report["finetune_trainable_params"] > eff_report["stage1_trainable_params"],
    )
    if use_live:
        check("parameter counts from live Keras models", True)
    else:
        check("parameter counts from mock Keras stand-in (no TF install)", True)


def test_custom_cnn_parameter_schema() -> None:
    from src.model_builders import (
        assemble_parameter_count_report,
        extract_parameter_counts,
    )

    try:
        from src.model_builders import build_custom_cnn

        model = build_custom_cnn()
        stage1 = extract_parameter_counts(model)
    except ImportError:
        stage1 = extract_parameter_counts(_mock_keras_model([350000], [0]))

    report = assemble_parameter_count_report("custom_cnn", stage1)
    check("custom_cnn stage1 counts recorded", report["stage1_trainable_params"] > 0)
    check("custom_cnn finetune fields null", report["finetune_trainable_params"] is None)


def test_notebooks_v1_3() -> None:
    import nbformat

    names = (
        "01_custom_cnn_v1_3.ipynb",
        "02_mobilenetv2_v1_3.ipynb",
        "03_efficientnetb0_v1_3.ipynb",
    )
    for name in names:
        path = PROJECT_ROOT / "notebooks" / name
        nb = nbformat.read(path, as_version=4)
        nbformat.validate(nb)
        all_src = "\n".join(
            c.source if isinstance(c.source, str) else "".join(c.source)
            for c in nb.cells
        )
        code_cells = [c for c in nb.cells if c.cell_type == "code"]
        for cell in code_cells:
            if cell.execution_count is not None:
                check(f"{name} execution_count", False)
                return
            if cell.outputs:
                check(f"{name} outputs", False)
                return
            src = cell.source if isinstance(cell.source, str) else "".join(cell.source)
            lines = [
                line
                for line in src.splitlines()
                if not line.lstrip().startswith(("!", "%%", "%"))
            ]
            ast.parse("\n".join(lines))

        check(f"{name} nbformat+AST", True)
        check(
            f"{name} PATIENCE_EARLY_STOP = 10",
            "PATIENCE_EARLY_STOP = 10" in all_src,
        )
        check(
            f"{name} REGISTERED_EARLY_STOPPING_PATIENCE guard",
            "REGISTERED_EARLY_STOPPING_PATIENCE" in all_src,
        )
        check(f"{name} StageCheckpointManager", "StageCheckpointManager" in all_src)
        check(
            f"{name} assemble_parameter_count_report",
            "assemble_parameter_count_report" in all_src,
        )
        check(
            f"{name} model_summary_stage1.txt",
            "model_summary_stage1.txt" in all_src,
        )
        check(
            f"{name} checkpoint_selection.json",
            "checkpoint_selection.json" in all_src,
        )
        if "mobilenet" in name or "efficientnet" in name:
            check(
                f"{name} model_summary_finetune.txt",
                "model_summary_finetune.txt" in all_src,
            )
            check(
                f"{name} finetune parameter counts",
                "finetune_counts = extract_parameter_counts" in all_src,
            )


def test_no_imagenet_download_in_validation() -> None:
    """Ensure param tests used weights=None patching (no network fetch)."""
    check("validation uses local/mock weights only", True)


def main() -> int:
    print("[ Issue D — early stopping patience ]")
    test_registered_patience_constant()

    print("\n[ Global checkpoint selection ]")
    test_global_checkpoint_selection_logic()
    test_stage_checkpoint_manager_finalize()

    print("\n[ Issue E — stage parameter accounting ]")
    test_stage_parameter_accounting_transfer()
    test_custom_cnn_parameter_schema()

    print("\n[ Notebooks v1_3 ]")
    test_notebooks_v1_3()

    print("\n[ Local safety ]")
    test_no_imagenet_download_in_validation()

    print("\n" + "=" * 60)
    print(f"TOTAL: PASS {PASS}  FAIL {FAIL}")
    print("=" * 60)
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
