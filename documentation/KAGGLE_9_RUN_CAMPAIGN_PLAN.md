# Kaggle 9-Run Campaign Plan

> **Phase:** CV-3C (updated from CV-3B)  
> **Date:** 2026-07-11  
> **Campaign:** 3 models × 3 seeds = 9 official full runs  
> **Policy:** One session = one model × one seed

---

## 1. Execution control mechanism

Official notebooks retain:

```python
SEEDS = [42, 123, 2026]   # frozen campaign list
SEEDS_TO_RUN = [<one seed>]  # session subset
```

| Notebook | `SEEDS_TO_RUN` in repo (post-CV-3C) | Action |
|----------|-------------------------------------|--------|
| `01_custom_cnn_v1_3.ipynb` | `[42]` (default) | Set per session: C01=`[42]`, C02=`[123]`, C03=`[2026]` |
| `02_mobilenetv2_v1_3.ipynb` | `[42]` (default) | Set per session: M01=`[42]`, M02=`[123]`, M03=`[2026]` |
| `03_efficientnetb0_v1_3.ipynb` | `[42]` (default) | Set per session: E01=`[42]`, E02=`[123]`, E03=`[2026]` |

All three notebooks validate: non-empty `SEEDS_TO_RUN`, subset of `SEEDS`, no duplicates. Training loop: `for seed in SEEDS_TO_RUN`.

**Preflight:** Run `notebooks/00_kaggle_preflight_cv3c.ipynb` K0–K4 before first Kaggle official run. See `KAGGLE_PREFLIGHT_AND_C01_OPERATOR_RUNBOOK.md`.

---

## 2. Stage A — Pre-flight (not scientific results)

| ID | Check | Pass criterion |
|----|-------|----------------|
| K0 | Environment | TF ≥2.15, GPU visible, `capture_environment()` succeeds |
| K1 | Dataset paths | Sample manifest paths resolve under `DATASET_ROOT` |
| K2 | Manifest SHA256 | `verify_manifest_sha256()` passes |
| K3 | Preprocessing | Model-specific diagnostics (EfficientNet mandatory) |
| K4 | Output write | Create/delete test file under `MODEL_OUTPUT_BASE` |
| K5 | Smoke compatibility | Optional: `RUN_MODE="smoke"` one seed — **NOT_FOR_REPORTING** |

---

## 3. Stage B — Custom CNN baseline

| Run ID | Notebook | SEEDS_TO_RUN | RUN_MODE | Gate |
|--------|----------|--------------|----------|------|
| C01 | 01 | `[42]` | full | K0–K2 |
| C02 | 01 | `[123]` | full | C01 validated |
| C03 | 01 | `[2026]` | full | C02 validated |

Lifecycle each: train → `verify_run_artifacts` → persist → local audit → register if `VALID_OFFICIAL_RUN`.

**Do not start MobileNetV2 (Stage C) if Custom CNN validity gate fails.**

---

## 4. Stage C — MobileNetV2

| Run ID | Notebook | SEEDS_TO_RUN | Gate |
|--------|----------|--------------|------|
| M01 | 02 | `[42]` | K0–K3 + baseline gate |
| M02 | 02 | `[123]` | M01 validated |
| M03 | 02 | `[2026]` | M02 validated |

Internet required for ImageNet weights on first M01 session.

---

## 5. Stage D — EfficientNetB0

| Run ID | Notebook | SEEDS_TO_RUN | Gate |
|--------|----------|--------------|------|
| E01 | 03 | `[42]` | K0–K3 **PASS** + Stage C gate |
| E02 | 03 | `[123]` | E01 validated |
| E03 | 03 | `[2026]` | E02 validated |

EfficientNet runs **only after K3 preprocessing preflight PASS** on target platform.

---

## 6. Stage E — Comparison (post-campaign)

After all 9 runs reach `VALID_OFFICIAL_RUN`:

1. Seed aggregation (CV-4 / external script — not in v1_3 notebooks)
2. Notebook 04 cross-model comparison
3. Error analysis
4. Slide/report injection

---

## 7. Session configuration matrix

| Session | Notebook file | Cell 1 config | Cell 5 platform |
|---------|---------------|---------------|-----------------|
| C01 | `01_custom_cnn_v1_3.ipynb` | `RUN_MODE=full`, `SEEDS_TO_RUN=[42]` | Colab Drive or Kaggle working |
| C02 | same | `SEEDS_TO_RUN=[123]` | same |
| C03 | same | `SEEDS_TO_RUN=[2026]` | same |
| M01 | `02_mobilenetv2_v1_3.ipynb` | `RUN_MODE=full`, `SEEDS_TO_RUN=[42]` | same |
| M02 | same | `SEEDS_TO_RUN=[123]` | same |
| M03 | same | `SEEDS_TO_RUN=[2026]` | same |
| E01 | `03_efficientnetb0_v1_3.ipynb` | `RUN_MODE=full`, `SEEDS_TO_RUN=[42]` | same |
| E02 | same | `SEEDS_TO_RUN=[123]` | same |
| E03 | same | `SEEDS_TO_RUN=[2026]` | same |

---

## 8. Why one-run-per-session

1. Colab/Kaggle free GPU timeouts exceed multi-seed full training budget.
2. Per-run timestamp directories avoid overwrite collisions.
3. Artifact loss isolated to one seed if disconnect occurs.
4. Aligns with CV-2/CV-3A execution control policy.
5. Simplifies validation and registry workflow.

---

## 9. Duplicate-run prevention

Before each session:

1. Check campaign tracker for existing `VALID_OFFICIAL_RUN` for same `(model, seed)`.
2. If exists → **skip** unless governance-approved re-run.
3. New attempts always create new timestamped `RUN_ID` — never delete prior dirs.

---

## 10. Storage budget (measured + estimated)

| Metric | Value | Label |
|--------|------:|-------|
| Smoke avg per run | 59.5 MB | MEASURED |
| 9-run lower bound | 535 MB | MEASURED (smoke-scale ×3 seeds) |
| Full-run upper bound | 0.7–1.5 GB | ESTIMATED |
| Dataset attach | ~1.1 GB | ESTIMATED |

---

## 11. Post-CV-3C status

| Item | Status |
|------|--------|
| NB01 `SEEDS_TO_RUN` | ✅ Supported (CV-3A + CV-3C validation) |
| NB02 `SEEDS_TO_RUN` | ✅ Supported (CV-3C) |
| NB03 `SEEDS_TO_RUN` | ✅ Supported (CV-3C) |
| Platform-aware paths (Kaggle/Colab) | ✅ `src/platform_config.py` (CV-3C) |
| Kaggle preflight package | ✅ Implemented — runtime PASS pending operator |
| Exact training resume | ⏳ Not implemented — full-restart policy |
