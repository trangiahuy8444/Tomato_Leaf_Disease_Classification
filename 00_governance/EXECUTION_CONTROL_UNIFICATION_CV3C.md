# Execution Control Unification — CV-3C

> **Classification:** `EXECUTION_CONTROL_ONLY`  
> **Date:** 2026-07-11

---

## 1. Before state

| Notebook | `SEEDS_TO_RUN` | Loop | Duplicate rejection |
|----------|----------------|------|-------------------|
| NB01 | Yes (`[42]`) | `SEEDS_TO_RUN` | Partial (CV-3A) |
| NB02 | No | `SEEDS` | No |
| NB03 | No | `SEEDS` | No |

---

## 2. After state

| Notebook | `SEEDS_TO_RUN` | Loop | Duplicate rejection |
|----------|----------------|------|-------------------|
| NB01 | Yes (`[42]`) | `SEEDS_TO_RUN` | Yes |
| NB02 | Yes (`[42]`) | `SEEDS_TO_RUN` | Yes |
| NB03 | Yes (`[42]`) | `SEEDS_TO_RUN` | Yes |

All notebooks:

```python
SEEDS = [42, 123, 2026]          # frozen official campaign
SEEDS_TO_RUN = [42]              # session selector — operator sets per run

_official_seed_set = set(SEEDS)
_seeds_to_run_set = set(SEEDS_TO_RUN)
if not _seeds_to_run_set.issubset(_official_seed_set):
    raise ValueError(...)
if not SEEDS_TO_RUN:
    raise ValueError("SEEDS_TO_RUN must not be empty")
if len(SEEDS_TO_RUN) != len(_seeds_to_run_set):
    raise ValueError("SEEDS_TO_RUN must not contain duplicate seeds")
```

Logs distinguish:

```python
print(f'SEEDS (official campaign): {SEEDS}')
print(f'SEEDS_TO_RUN (this session): {SEEDS_TO_RUN}')
```

---

## 3. Affected cells

| Notebook | Cell 1 (config) | Cell 9 (training loop) |
|----------|-----------------|------------------------|
| `01_custom_cnn_v1_3.ipynb` | Duplicate-seed validation added | Unchanged (`SEEDS_TO_RUN`) |
| `02_mobilenetv2_v1_3.ipynb` | `SEEDS_TO_RUN` block + validation added | `SEEDS` → `SEEDS_TO_RUN` |
| `03_efficientnetb0_v1_3.ipynb` | `SEEDS_TO_RUN` block + validation added | `SEEDS` → `SEEDS_TO_RUN` |

---

## 4. Invariance statement

**Unchanged:**

- `SEEDS = [42, 123, 2026]` (official 9-run campaign)
- `RUN_MODE` values (NB01=`full`, NB02/03=`smoke` in repo default)
- Model architecture, preprocessing, augmentation, optimizer, LR, epochs, patience
- Checkpoint policy, evaluation metrics, manifests, splits, class mapping

**Changed:**

- Session execution iterates `SEEDS_TO_RUN` only (NB02/03)
- Validation rejects empty, out-of-campaign, or duplicate session seeds

---

## 5. Campaign identity preservation

Official campaign mapping unchanged:

| Run | Notebook | `SEEDS_TO_RUN` |
|-----|----------|----------------|
| C01–C03 | 01 | `[42]`, `[123]`, `[2026]` |
| M01–M03 | 02 | `[42]`, `[123]`, `[2026]` |
| E01–E03 | 03 | `[42]`, `[123]`, `[2026]` |

Policy: **ONE SESSION = ONE MODEL × ONE SEED**
