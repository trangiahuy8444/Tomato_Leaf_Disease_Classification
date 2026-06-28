#!/usr/bin/env python3
"""Phase 3B.2 — smoke evaluation and two-stage config validation."""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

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


def test_num_test_images_matches_predictions() -> None:
    from src.evaluation_utils import aggregate_source_group_predictions

    class_names = ["c0"]
    preds = []
    probs = []
    for i in range(6):
        preds.append(
            {
                "image_id": f"i{i}",
                "relative_path": "x",
                "class_name": "c0",
                "class_index": 0,
                "source_group_id": f"sg_{i // 2}",
                "true_label": "c0",
                "true_label_index": 0,
                "predicted_label": "c0",
                "predicted_label_index": 0,
                "prob_0": 0.7,
                "prob_1": 0.3,
            }
        )
        probs.append([0.7, 0.3])
    _, metrics = aggregate_source_group_predictions(
        preds, np.array(probs), class_names, "t", 42, "smoke"
    )
    check("num_test_images == len(predictions)", metrics["num_test_images"] == 6)
    check("num_test_source_groups == 3", metrics["num_test_source_groups"] == 3)


def test_multi_image_mean_aggregation() -> None:
    from src.evaluation_utils import aggregate_source_group_predictions

    class_names = ["a"]
    preds = [
        {
            "image_id": "1",
            "relative_path": "x",
            "class_name": "a",
            "class_index": 0,
            "source_group_id": "sg_multi",
            "true_label": "a",
            "true_label_index": 0,
            "predicted_label": "a",
            "predicted_label_index": 0,
            "prob_0": 0.6,
        },
        {
            "image_id": "2",
            "relative_path": "x",
            "class_name": "a",
            "class_index": 0,
            "source_group_id": "sg_multi",
            "true_label": "a",
            "true_label_index": 0,
            "predicted_label": "a",
            "predicted_label_index": 0,
            "prob_0": 0.8,
        },
    ]
    probs = np.array([[0.6], [0.8]])
    sg_preds, _ = aggregate_source_group_predictions(
        preds, probs, class_names, "t", 42, "smoke"
    )
    check("one multi-image source group", len(sg_preds) == 1)
    check("source_group_size == 2", sg_preds[0]["source_group_size"] == 2)
    check("avg_prob_0 == 0.7", abs(sg_preds[0]["avg_prob_0"] - 0.7) < 1e-6)


def test_smoke_test_subset_policy() -> None:
    from src.data_pipeline import (
        build_smoke_test_subset_by_source_groups,
        validate_smoke_test_has_multi_image_group,
        load_manifest,
        CANONICAL_MANIFEST_SHA256,
    )

    base = PROJECT_ROOT / "colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests"
    test_rows = load_manifest(base, "test")
    subset = build_smoke_test_subset_by_source_groups(
        test_rows, target_source_groups=20, seed=42
    )
    validate_smoke_test_has_multi_image_group(subset)

    from collections import Counter, defaultdict

    selected_groups = {r["source_group_id"] for r in subset}
    full_groups = defaultdict(list)
    for r in test_rows:
        full_groups[r["source_group_id"]].append(r)

    for sgid in selected_groups:
        expected_n = len(full_groups[sgid])
        actual_n = sum(1 for r in subset if r["source_group_id"] == sgid)
        if actual_n != expected_n:
            check(f"group {sgid} complete", False, f"{actual_n} != {expected_n}")
            return
    check("all selected group images included", True)

    sizes = Counter(r["source_group_id"] for r in subset)
    check("at least one multi-image group", max(sizes.values()) > 1)

    mosaic = "Tomato___Tomato_mosaic_virus"
    mosaic_multi = any(
        len(full_groups[sgid]) > 1
        for sgid in selected_groups
        if full_groups[sgid][0]["class_name"] == mosaic
    )
    check("includes mosaic multi-image group when available", mosaic_multi)

    for fname, expected in CANONICAL_MANIFEST_SHA256.items():
        actual = hashlib.sha256((base / fname).read_bytes()).hexdigest()
        check(f"canonical manifest unchanged: {fname}", actual == expected)


def test_stage_config_smoke_and_full() -> None:
    from src.training_utils import build_training_config

    mv2_smoke = build_training_config(
        model_name="mobilenetv2",
        run_mode="smoke",
        seed=42,
        batch_size=32,
        num_classes=10,
        image_size=(224, 224),
        canonical_run_id="x",
        early_stopping_patience=10,
        reduce_lr_patience=5,
    )
    check("mobilenetv2 smoke stage1 <= 2", mv2_smoke["stage1_epochs_max"] <= 2)
    check("mobilenetv2 smoke finetune <= 2", mv2_smoke["finetune_epochs_max"] <= 2)

    eff_smoke = build_training_config(
        model_name="efficientnetb0",
        run_mode="smoke",
        seed=42,
        batch_size=32,
        num_classes=10,
        image_size=(224, 224),
        canonical_run_id="x",
        early_stopping_patience=10,
        reduce_lr_patience=5,
    )
    check("efficientnet smoke finetune <= 2", eff_smoke["finetune_epochs_max"] <= 2)

    mv2_full = build_training_config(
        model_name="mobilenetv2",
        run_mode="full",
        seed=42,
        batch_size=32,
        num_classes=10,
        image_size=(224, 224),
        canonical_run_id="x",
        early_stopping_patience=10,
        reduce_lr_patience=5,
    )
    check("mobilenetv2 full stage1 == 30", mv2_full["stage1_epochs_max"] == 30)
    check("mobilenetv2 full finetune == 30", mv2_full["finetune_epochs_max"] == 30)
    check("mobilenetv2 full finetune_lr == 1e-5", mv2_full["finetune_learning_rate"] == 1e-5)

    cnn_full = build_training_config(
        model_name="custom_cnn",
        run_mode="full",
        seed=42,
        batch_size=32,
        num_classes=10,
        image_size=(224, 224),
        canonical_run_id="x",
        early_stopping_patience=10,
        reduce_lr_patience=5,
    )
    check("custom cnn full stage1 == 80", cnn_full["stage1_epochs_max"] == 80)

    required = {
        "stage1_epochs_max",
        "finetune_epochs_max",
        "stage1_learning_rate",
        "finetune_learning_rate",
        "fine_tune_at",
        "pretrained_weights",
        "checkpoint_monitor",
        "early_stopping_monitor",
    }
    missing = required - set(mv2_full.keys())
    check("config records stage-specific settings", not missing, str(missing))


def test_notebooks_v1_2() -> None:
    import nbformat

    for name in (
        "01_custom_cnn_v1_2.ipynb",
        "02_mobilenetv2_v1_2.ipynb",
        "03_efficientnetb0_v1_2.ipynb",
    ):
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
        check(f"{name} uses build_training_config", "build_training_config" in all_src)
        check(
            f"{name} early API guard",
            "Incompatible capture_environment API" in all_src,
        )
        if "mobilenet" in name or "efficientnet" in name:
            check(
                f"{name} finetune_epochs_max from config",
                "config['finetune_epochs_max']" in all_src,
            )


def main() -> int:
    print("[ Issue A — num_test_images ]")
    test_num_test_images_matches_predictions()

    print("\n[ Issue B — multi-image aggregation ]")
    test_multi_image_mean_aggregation()
    test_smoke_test_subset_policy()

    print("\n[ Issue C — stage config ]")
    test_stage_config_smoke_and_full()

    print("\n[ Notebooks v1_2 ]")
    test_notebooks_v1_2()

    print("\n" + "=" * 60)
    print(f"TOTAL: PASS {PASS}  FAIL {FAIL}")
    print("=" * 60)
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
