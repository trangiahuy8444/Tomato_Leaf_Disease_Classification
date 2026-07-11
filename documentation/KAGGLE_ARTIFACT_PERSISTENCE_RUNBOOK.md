# Kaggle Artifact Persistence Runbook

> **Phase:** CV-3B  
> **Date:** 2026-07-11  
> **Applies to:** Official v1_3 per-run directories on Kaggle GPU

---

## 1. Principle

**One session = one model × one seed.** Persist immediately after `verify_run_artifacts()` passes. Never rely on Kaggle kernel RAM or `/kaggle/working/` surviving beyond session end.

---

## 2. Output layout on Kaggle

```text
/kaggle/working/
└── colab_artifacts/
    ├── custom_cnn/
    │   └── custom_cnn_full_seed42_<timestamp>/
    ├── mobilenetv2/
    └── efficientnetb0/
```

Notebook Cell 5 must set:

```python
MODEL_OUTPUT_BASE = Path("/kaggle/working/colab_artifacts/<model_name>")
```

---

## 3. Persistence lifecycle (per run)

| Step | Action | Automatic? |
|------|--------|:----------:|
| 1 | Training completes | Auto |
| 2 | `verify_run_artifacts(RUN_DIR)` | Auto (Cell 9) |
| 3 | Confirm `run_metadata.status == completed` | Auto |
| 4 | Save Kaggle Output dataset / download ZIP | **Operator** |
| 5 | Copy to durable storage (Drive/local git LFS excluded) | **Operator** |
| 6 | Re-hash `artifact_checksums.json` locally | **Operator** |
| 7 | Register in `RESULT_REGISTRY.md` if validation gate passes | **Operator** |

---

## 4. Kaggle Output dataset procedure

After each successful run:

1. Open **Save Version → Save & Run All** or manual save from notebook menu.
2. Create/update Output dataset: `tomato-leaf-runs-<model>-seed<N>-<date>`.
3. Include entire `RUN_DIR` plus `environment.json` from that run.
4. Record Output dataset slug in run log / DECISION_LOG if first use.

**Do not** overwrite prior official run outputs — timestamped directories are immutable audit records.

---

## 5. Minimum files to verify before persisting

From `src/artifact_utils.REQUIRED_ARTIFACTS`:

- `run_metadata.json` (status completed)
- `best_checkpoint/best_model.keras`
- `test_predictions_*.csv`
- `image_level_metrics.json`, `source_group_level_metrics.json`
- `artifact_checksums.json`

TL models also require `model_summary_finetune.txt`, `training_history_finetune.csv`.

---

## 6. Colab parity (same runbook logic)

| Colab | Kaggle equivalent |
|-------|-------------------|
| Auto-sync to Drive | Manual Output dataset |
| `PROJECT_ROOT` on Drive | `/kaggle/working/` + Output |
| Drive disconnect risk | Session timeout risk |

Colab: verify files on Drive path after session, not only `/content/`.

---

## 7. Failure cases

| Case | Action |
|------|--------|
| Kernel died before checkpoint | Nothing to persist; full re-run |
| Checkpoint exists, no test metrics | Persist checkpoint dir for audit; do not register; re-evaluate or re-run |
| Duplicate RUN_ID directories | Never merge; pick valid via checksum + validation gate |
| Output save failed | Re-run **export only** from local copy if still in memory — otherwise re-run from checkpoint |

---

## 8. Storage planning (measured smoke basis)

| Model | Smoke run total | Checkpoint share |
|-------|----------------:|-----------------:|
| custom_cnn | 11.2 MB | 10.7 MB |
| mobilenetv2 | 56.9 MB | 56.3 MB |
| efficientnetb0 | 110.4 MB | 109.9 MB |

Plan **≥2 GB** free working space for EfficientNet full run (checkpoints + logs + headroom).

---

## 9. Pre-persist checklist

```text
[ ] verify_run_artifacts(RUN_DIR, "full") passed
[ ] run_metadata.status == "completed"
[ ] run_mode == "full" and not_for_reporting == false
[ ] artifact_checksums.json present
[ ] best_checkpoint/best_model.keras loads without error
[ ] Output dataset saved OR ZIP downloaded
[ ] Run ID recorded in campaign tracker (KAGGLE_9_RUN_CAMPAIGN_PLAN.md)
```
