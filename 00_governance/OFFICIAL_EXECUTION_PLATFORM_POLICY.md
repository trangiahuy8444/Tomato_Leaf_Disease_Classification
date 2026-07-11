# Official Execution Platform Policy

> **Phase:** CV-3B  
> **Date:** 2026-07-11  
> **Status:** Active for official 9-run campaign

---

## 1. Policy statement

Official experiments (3 models × 3 seeds) may execute on **Google Colab** or **Kaggle GPU** using the **same canonical notebooks** (`*_v1_3.ipynb`) and **same scientific configuration**. Platform differences are limited to **path bootstrap**, **persistence mechanics**, and **session execution control**.

---

## 2. Canonical scientific surface (immutable without approval)

| Domain | Source of truth |
|--------|-----------------|
| Splits / manifests | `v3_1_1_20260626T064606Z` + SHA256 in `data_pipeline.py` |
| Architectures | `src/model_builders.py` |
| Training protocol | `build_training_config()` + `TRAINING_PROTOCOL_v1.md` |
| Seeds (campaign) | `[42, 123, 2026]` |
| Evaluation | `src/evaluation_utils.py` |
| Artifacts | `ARTIFACT_SCHEMA_v1_3.md` |

---

## 3. Allowed platform-specific differences

| Change class | Examples | Allowed? |
|--------------|----------|:--------:|
| `PATH_PORTABILITY_ONLY` | `PROJECT_ROOT`, `DATASET_ROOT`, `MODEL_OUTPUT_BASE` | ✓ |
| `EXECUTION_CONTROL_ONLY` | `SEEDS_TO_RUN`, `RUN_MODE` (smoke vs full) | ✓ |
| `INTERRUPTION_RECOVERY_ONLY` | Future resume helpers (not yet implemented) | ✓ with audit |
| `SCIENTIFIC_CHANGE` | LR, epochs, preprocessing, architecture | ✗ without approval |

---

## 4. Platform comparison

| Criterion | Colab + Drive | Kaggle GPU |
|-----------|---------------|------------|
| Path defaults in notebooks | Hardcoded Drive | **Requires Cell 5 edit** |
| Persistence | Drive mount | Output dataset / download |
| Internet (ImageNet) | Usually on | Must enable explicitly |
| Session length | Variable disconnect | ~12h cap |
| GPU | T4 typical | P100/T4 typical |
| Maturity in repo | CV-3A C01 prep | CV-3B audit only |

---

## 5. Platform recommendation (CV-3B)

**MIXED_PLATFORM_ACCEPTABLE_WITH_CONTROLS**

Controls required:

1. Same manifest SHA256 verification on both platforms.
2. K3 EfficientNet preflight on each new platform/TF version.
3. Record `environment.json` per run; compare TF/CUDA across platforms.
4. One model × one seed per session (`SEEDS_TO_RUN`).
5. Persist artifacts before closing session.
6. Do not register runs until post-validation gate passes.

Colab remains the **default** for C01 (CV-3A preparation complete). Kaggle is **approved alternate** after K0–K5 preflight.

---

## 6. Notebook strategy verdict

**OPTION C — make canonical notebooks platform-portable** (preferred)

- Avoid duplicated scientific logic (reject OPTION B unless bootstrap-only wrappers added later).
- Thin launcher notebooks optional **only** for path/bootstrap (no training logic fork).

Current state: portability via **operator-edited Cell 5**, not automated detection.

---

## 7. Prohibited practices

- Running all 3 seeds in one session (timeout risk)
- Using smoke metrics in reports
- Mixing platforms for same `(model, seed)` without documenting both in audit trail
- `weights=None` fallback on TL models
- Editing canonical manifests on platform

---

## 8. Internet policy (pretrained weights)

MobileNetV2 and EfficientNetB0 require `weights="imagenet"` at build time.

| Platform setting | Requirement |
|------------------|-------------|
| Kaggle Internet | **ON** for first TL build per session |
| Failure mode | Build error — stop run; do not substitute random init |

---

## 9. Governance cross-links

- Minimal package: `documentation/MINIMAL_REMOTE_TRAINING_PACKAGE.md`
- Kaggle dataset: `00_governance/KAGGLE_DATASET_COMPATIBILITY_AUDIT.md`
- Preprocessing: `00_governance/KAGGLE_PREPROCESSING_PREFLIGHT.md`
- Recovery: `00_governance/INTERRUPTION_RECOVERY_AUDIT.md`
- Campaign: `documentation/KAGGLE_9_RUN_CAMPAIGN_PLAN.md`
- State machine: `00_governance/OFFICIAL_RUN_STATE_MACHINE.md`
