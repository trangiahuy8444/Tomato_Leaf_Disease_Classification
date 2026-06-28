#!/usr/bin/env python3
"""Generate Phase 3B.2 training notebooks (*_v1_2.ipynb) from v1_1 templates."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"

CONFIG_CELL = '''# ── Run Configuration ───────────────────────────────────────────────
MODEL_NAME  = "{model_name}"
RUN_MODE    = "smoke"   # Change to "full" for real training

SEEDS       = [42, 123, 2026]
BATCH_SIZE  = 32
PATIENCE_EARLY_STOP = 15
PATIENCE_REDUCE_LR  = 5
IMAGE_SIZE  = (224, 224)

# Smoke mode sizes — test uses source-group selection (Phase 3B.2)
SMOKE_TRAIN_N = 200
SMOKE_VAL_N   = 50
SMOKE_TEST_SOURCE_GROUPS = 20

print(f'MODEL: {{MODEL_NAME}} | RUN_MODE: {{RUN_MODE}} | SEEDS: {{SEEDS}}')
if RUN_MODE == 'smoke':
    print('SMOKE MODE: pipeline test only — do NOT report these metrics')
'''

IMPORT_CELL = '''import inspect

from src.data_pipeline import (
    verify_manifest_sha256, load_manifest, load_class_mapping,
    get_class_names, build_tf_dataset, build_augmentation_layer,
    CANONICAL_RUN_ID as _EXPECTED_RUN_ID,
)
from src.model_builders import get_model_info, save_model_summary
from src.training_utils import (
    set_global_seed, build_callbacks, run_training_stage,
    load_best_checkpoint, export_training_history,
    build_training_config, prepare_run_data_splits,
)
import src.reproducibility as reproducibility
from src.reproducibility import capture_environment
from src.evaluation_utils import (
    predict_probabilities, compute_image_level_metrics,
    aggregate_source_group_predictions, export_predictions_csv,
    export_classification_report_csv, export_confusion_matrix,
    export_training_curves,
)
from src.artifact_utils import (
    create_run_metadata, mark_run_completed, mark_run_failed,
    save_artifact_checksums, get_checkpoint_size, verify_run_artifacts,
    write_run_log, write_metadata, _write_metadata,
)

print(
    "[reproducibility] Loaded from:",
    inspect.getfile(reproducibility),
)
print(
    "[reproducibility] capture_environment signature:",
    inspect.signature(reproducibility.capture_environment),
)

_required = {
    "dataset_slug",
    "dataset_download_method",
    "split_seed",
}
_actual = set(
    inspect.signature(reproducibility.capture_environment).parameters
)
_missing = _required - _actual
if _missing:
    raise RuntimeError(
        "Incompatible capture_environment API. "
        f"Missing parameters: {{sorted(_missing)}}"
    )

print("All src modules imported successfully")
'''

EXCEPT_BLOCK = '''    except Exception as _exc:
        log_lines.append('STATUS=FAILED')
        log_lines.append(f'ERROR={_exc}')
        if RUN_MODE == 'smoke':
            log_lines.append('NOT_FOR_REPORTING=true')
            log_lines.append('INCOMPLETE_SMOKE_RUN=true')
        write_run_log(log_lines, RUN_DIR / 'run_log.txt')
        mark_run_failed(metadata, RUN_DIR, str(_exc))
        metadata['not_for_reporting'] = True
        if RUN_MODE == 'smoke':
            metadata['incomplete_smoke_run'] = True
        write_metadata(metadata, RUN_DIR)
        raise'''


def _loop_common_start() -> str:
    return '''for seed in SEEDS:
    ts = _dt.datetime.now(_dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    RUN_ID = f'{MODEL_NAME}_{RUN_MODE}_seed{seed}_{ts}'
    RUN_DIR = MODEL_OUTPUT_BASE / RUN_ID
    RUN_DIR.mkdir(parents=True, exist_ok=True)

    log_lines = [
        f'RUN_ID={RUN_ID}', f'MODEL_NAME={MODEL_NAME}',
        f'SEED={seed}', f'RUN_MODE={RUN_MODE}',
        f'CANONICAL_RUN_ID={CANONICAL_RUN_ID}',
    ]

    set_global_seed(seed)

    config = build_training_config(
        model_name=MODEL_NAME,
        run_mode=RUN_MODE,
        seed=seed,
        batch_size=BATCH_SIZE,
        num_classes=NUM_CLASSES,
        image_size=IMAGE_SIZE,
        canonical_run_id=CANONICAL_RUN_ID,
        early_stopping_patience=PATIENCE_EARLY_STOP,
        reduce_lr_patience=PATIENCE_REDUCE_LR,
    )

    _train_rows, _val_rows, _test_rows = prepare_run_data_splits(
        train_rows, val_rows, test_rows, RUN_MODE, seed,
        smoke_train_n=SMOKE_TRAIN_N,
        smoke_val_n=SMOKE_VAL_N,
        smoke_test_source_groups=SMOKE_TEST_SOURCE_GROUPS,
    )

    print(
        f'Split sizes — train={{len(_train_rows)}}, '
        f'val={{len(_val_rows)}}, test={{len(_test_rows)}}'
    )
'''


def _loop_common_eval_finalize() -> str:
    return '''
        img_preds, img_probs = predict_probabilities(model, test_ds, _test_rows, class_names)
        img_metrics = compute_image_level_metrics(
            img_preds, class_names, MODEL_NAME, seed, RUN_MODE
        )
        _cm_img = img_metrics.pop('confusion_matrix')
        with open(RUN_DIR / 'image_level_metrics.json', 'w') as _f:
            json.dump(img_metrics, _f, indent=2)
        img_metrics['confusion_matrix'] = _cm_img
        export_predictions_csv(img_preds, class_names,
            RUN_DIR / 'test_predictions_image_level.csv',
            MODEL_NAME, seed, RUN_MODE, level='image-level')
        export_classification_report_csv(
            img_metrics, class_names,
            RUN_DIR / 'classification_report_image_level.csv')
        export_confusion_matrix(
            _cm_img, class_names,
            RUN_DIR / 'confusion_matrix_image_level.png',
            title=f'{MODEL_NAME} seed={seed} {RUN_MODE} IMAGE-LEVEL')

        sg_preds, sg_metrics = aggregate_source_group_predictions(
            img_preds, img_probs, class_names, MODEL_NAME, seed, RUN_MODE
        )
        _cm_sg = sg_metrics.pop('confusion_matrix')
        with open(RUN_DIR / 'source_group_level_metrics.json', 'w') as _f:
            json.dump(sg_metrics, _f, indent=2)
        sg_metrics['confusion_matrix'] = _cm_sg
        export_predictions_csv(sg_preds, class_names,
            RUN_DIR / 'test_predictions_source_group_level.csv',
            MODEL_NAME, seed, RUN_MODE, level='source-group-level')
        export_classification_report_csv(
            sg_metrics, class_names,
            RUN_DIR / 'classification_report_source_group_level.csv')
        export_confusion_matrix(
            _cm_sg, class_names,
            RUN_DIR / 'confusion_matrix_source_group_level.png',
            title=f'{MODEL_NAME} seed={seed} {RUN_MODE} SOURCE-GROUP')

        with open(RUN_DIR / 'model_size.json', 'w') as _f:
            json.dump(get_checkpoint_size(RUN_DIR / 'best_checkpoint'), _f, indent=2)
        elapsed = time.time() - t_start
        timing = {'total_elapsed_seconds': round(elapsed, 1),
                  'stage1_elapsed_seconds': stage1['elapsed_seconds']}
        with open(RUN_DIR / 'timing.json', 'w') as _f:
            json.dump(timing, _f, indent=2)
        env = capture_environment(
            dataset_slug="kaustubhb999/tomatoleaf",
            dataset_download_method="canonical_eda_manifests",
            split_seed=42,
        )
        with open(RUN_DIR / 'environment.json', 'w') as _f:
            json.dump(env, _f, indent=2)

        log_lines.append('STATUS=COMPLETED')
        write_run_log(log_lines, RUN_DIR / 'run_log.txt')
        save_artifact_checksums(RUN_DIR)
        mark_run_completed(metadata, RUN_DIR)
        verify_run_artifacts(RUN_DIR, run_mode=RUN_MODE)

        smoke_warning = ' *** SMOKE — NOT FOR REPORTING ***' if RUN_MODE == 'smoke' else ''
        print(f'\\n{"="*60}')
        print(f'COMPLETED: {RUN_ID}{smoke_warning}')
        print(f'Image-level  accuracy: {img_metrics["accuracy"]:.4f}')
        print(f'Source-group accuracy: {sg_metrics["accuracy"]:.4f}')
        print(f'Num test images: {img_metrics["num_test_images"]} | '
              f'Source groups: {sg_metrics["num_test_source_groups"]}')
        print(f'{"="*60}\\n')

''' + EXCEPT_BLOCK


def cnn_loop() -> str:
    return (
        _loop_common_start()
        + '''
    preprocess_fn = None
    aug_layer = build_augmentation_layer()
    train_ds = build_tf_dataset(_train_rows, DATASET_ROOT, BATCH_SIZE,
                               preprocess_fn=preprocess_fn,
                               augmentation_layer=aug_layer,
                               shuffle=True, seed=seed)
    val_ds   = build_tf_dataset(_val_rows, DATASET_ROOT, BATCH_SIZE,
                               preprocess_fn=preprocess_fn,
                               augmentation_layer=None, shuffle=False)
    test_ds  = build_tf_dataset(_test_rows, DATASET_ROOT, BATCH_SIZE,
                               preprocess_fn=preprocess_fn,
                               augmentation_layer=None, shuffle=False)

    from src.model_builders import build_custom_cnn
    model = build_custom_cnn(num_classes=NUM_CLASSES)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=config['stage1_learning_rate']),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )

    model_info = get_model_info(model)
    print(f'Parameters: {model_info["total_params"]:,} total, '
          f'{model_info["trainable_params"]:,} trainable')

    metadata = create_run_metadata(RUN_ID, MODEL_NAME, seed, RUN_MODE,
                                   CANONICAL_RUN_ID, config)
    write_metadata(metadata, RUN_DIR)
    with open(RUN_DIR / 'config.json', 'w') as _f:
        json.dump(config, _f, indent=2)
    save_model_summary(model, RUN_DIR / 'model_summary.txt')
    with open(RUN_DIR / 'parameter_count.json', 'w') as _f:
        json.dump(model_info, _f, indent=2)

    callbacks_s1 = build_callbacks(
        checkpoint_dir=RUN_DIR / 'best_checkpoint',
        run_log_path=RUN_DIR / 'training_history.csv',
        monitor=config['checkpoint_monitor'],
        early_stopping_patience=config['early_stopping_patience'],
        reduce_lr_patience=config['reduce_lr_patience'],
    )
    t_start = time.time()
    try:
        stage1 = run_training_stage(
            model, train_ds, val_ds, callbacks_s1,
            epochs=config['stage1_epochs_max'], stage_name='stage1',
        )
        log_lines.append(f'STAGE1_EPOCHS={stage1["epochs_run"]}')
        log_lines.append(f'STAGE1_BEST_VAL_LOSS={stage1["best_val_loss"]:.4f}')
        all_history = stage1['history']

        load_best_checkpoint(model, RUN_DIR / 'best_checkpoint')
        export_training_history(all_history, RUN_DIR / 'training_history.csv')
        export_training_curves(
            RUN_DIR / 'training_history.csv',
            RUN_DIR / 'training_curves.png',
            title=f'{MODEL_NAME} seed={seed} {RUN_MODE}'
        )
'''
        + _loop_common_eval_finalize()
    )


def transfer_loop(model_name: str, preprocess_import: str, build_fn: str) -> str:
    timing_extra = "        timing['finetune_elapsed_seconds'] = stage2['elapsed_seconds']\n"
    return (
        _loop_common_start()
        + f'''
    preprocess_fn = {preprocess_import}
    aug_layer = build_augmentation_layer()
    train_ds = build_tf_dataset(_train_rows, DATASET_ROOT, BATCH_SIZE,
                               preprocess_fn=preprocess_fn,
                               augmentation_layer=aug_layer,
                               shuffle=True, seed=seed)
    val_ds   = build_tf_dataset(_val_rows, DATASET_ROOT, BATCH_SIZE,
                               preprocess_fn=preprocess_fn,
                               augmentation_layer=None, shuffle=False)
    test_ds  = build_tf_dataset(_test_rows, DATASET_ROOT, BATCH_SIZE,
                               preprocess_fn=preprocess_fn,
                               augmentation_layer=None, shuffle=False)

    from src.model_builders import {build_fn}, apply_finetune_unfreeze
    model = {build_fn}(num_classes=NUM_CLASSES)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=config['stage1_learning_rate']),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )

    model_info = get_model_info(model)
    print(f'Parameters: {{model_info["total_params"]:,}} total, '
          f'{{model_info["trainable_params"]:,}} trainable')

    metadata = create_run_metadata(RUN_ID, MODEL_NAME, seed, RUN_MODE,
                                   CANONICAL_RUN_ID, config)
    write_metadata(metadata, RUN_DIR)
    with open(RUN_DIR / 'config.json', 'w') as _f:
        json.dump(config, _f, indent=2)
    save_model_summary(model, RUN_DIR / 'model_summary.txt')
    with open(RUN_DIR / 'parameter_count.json', 'w') as _f:
        json.dump(model_info, _f, indent=2)

    callbacks_s1 = build_callbacks(
        checkpoint_dir=RUN_DIR / 'best_checkpoint',
        run_log_path=RUN_DIR / 'training_history.csv',
        monitor=config['checkpoint_monitor'],
        early_stopping_patience=config['early_stopping_patience'],
        reduce_lr_patience=config['reduce_lr_patience'],
    )
    t_start = time.time()
    try:
        stage1 = run_training_stage(
            model, train_ds, val_ds, callbacks_s1,
            epochs=config['stage1_epochs_max'], stage_name='stage1',
        )
        log_lines.append(f'STAGE1_EPOCHS={{stage1["epochs_run"]}}')
        log_lines.append(f'STAGE1_BEST_VAL_LOSS={{stage1["best_val_loss"]:.4f}}')
        all_history = stage1['history']

        apply_finetune_unfreeze(model, MODEL_NAME, config['fine_tune_at'])
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=config['finetune_learning_rate']),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        callbacks_ft = build_callbacks(
            checkpoint_dir=RUN_DIR / 'best_checkpoint',
            run_log_path=RUN_DIR / 'training_history_finetune.csv',
            monitor=config['checkpoint_monitor'],
            early_stopping_patience=config['early_stopping_patience'],
            reduce_lr_patience=config['reduce_lr_patience'],
        )
        stage2 = run_training_stage(
            model, train_ds, val_ds, callbacks_ft,
            epochs=config['finetune_epochs_max'], stage_name='finetune',
        )
        log_lines.append(f'FINETUNE_EPOCHS={{stage2["epochs_run"]}}')
        log_lines.append(f'FINETUNE_BEST_VAL_LOSS={{stage2["best_val_loss"]:.4f}}')
        for k, v in stage2['history'].items():
            all_history[k] = all_history.get(k, []) + v

        load_best_checkpoint(model, RUN_DIR / 'best_checkpoint')
        export_training_history(all_history, RUN_DIR / 'training_history.csv')
        export_training_curves(
            RUN_DIR / 'training_history.csv',
            RUN_DIR / 'training_curves.png',
            title=f'{{MODEL_NAME}} seed={{seed}} {{RUN_MODE}}'
        )
'''
        + _loop_common_eval_finalize().replace(
            "        timing = {'total_elapsed_seconds': round(elapsed, 1),\n"
            "                  'stage1_elapsed_seconds': stage1['elapsed_seconds']}\n"
            "        with open(RUN_DIR / 'timing.json', 'w') as _f:\n"
            "            json.dump(timing, _f, indent=2)\n",
            "        timing = {'total_elapsed_seconds': round(elapsed, 1),\n"
            "                  'stage1_elapsed_seconds': stage1['elapsed_seconds']}\n"
            + timing_extra
            + "        with open(RUN_DIR / 'timing.json', 'w') as _f:\n"
            "            json.dump(timing, _f, indent=2)\n",
        )
    )


SPECS = [
    {
        "src": "01_custom_cnn_v1_1.ipynb",
        "dst": "01_custom_cnn_v1_2.ipynb",
        "title": "# 01 — Custom CNN Training (v1.2)",
        "model_name": "custom_cnn",
        "output_dir": "custom_cnn",
        "loop": cnn_loop(),
    },
    {
        "src": "02_mobilenetv2_v1_1.ipynb",
        "dst": "02_mobilenetv2_v1_2.ipynb",
        "title": "# 02 — MobileNetV2 Transfer Learning (v1.2)",
        "model_name": "mobilenetv2",
        "output_dir": "mobilenetv2",
        "loop": transfer_loop(
            "mobilenetv2",
            "__import__('tensorflow.keras.applications.mobilenet_v2', fromlist=['preprocess_input']).preprocess_input",
            "build_mobilenetv2_feature_extraction",
        ),
    },
    {
        "src": "03_efficientnetb0_v1_1.ipynb",
        "dst": "03_efficientnetb0_v1_2.ipynb",
        "title": "# 03 — EfficientNetB0 Transfer Learning (v1.2)",
        "model_name": "efficientnetb0",
        "output_dir": "efficientnetb0",
        "loop": transfer_loop(
            "efficientnetb0",
            "__import__('tensorflow.keras.applications.efficientnet', fromlist=['preprocess_input']).preprocess_input",
            "build_efficientnetb0_feature_extraction",
        ),
    },
]


def generate(spec: dict) -> None:
    nb = json.loads((NOTEBOOKS / spec["src"]).read_text())

    header = nb["cells"][0]["source"]
    if isinstance(header, list):
        header = "".join(header)
    lines = header.splitlines()
    lines[0] = spec["title"]
    if "v1.2" not in header:
        lines.insert(
            2,
            "> **Governance:** Phase 3B.2 — smoke evaluation + stage config fix.",
        )
        lines.insert(
            3,
            "> See `documentation/COLAB_TRAINING_GUIDE_v1_2.md`.",
        )
    nb["cells"][0]["source"] = ["\n".join(lines) + "\n"]

    nb["cells"][1]["source"] = [CONFIG_CELL.format(model_name=spec["model_name"])]
    nb["cells"][6]["source"] = [IMPORT_CELL]

    paths_cell = "".join(nb["cells"][5]["source"])
    paths_cell = paths_cell.replace(
        f'colab_artifacts/{spec["output_dir"]}"',
        f'colab_artifacts/{spec["output_dir"]}"',
    )
    nb["cells"][5]["source"] = [paths_cell]

    nb["cells"][9]["source"] = [spec["loop"]]

    for cell in nb["cells"]:
        if cell["cell_type"] == "code":
            cell["execution_count"] = None
            cell["outputs"] = []

    out = NOTEBOOKS / spec["dst"]
    out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
    print(f"Wrote {out}")


def main() -> None:
    for spec in SPECS:
        generate(spec)


if __name__ == "__main__":
    main()
