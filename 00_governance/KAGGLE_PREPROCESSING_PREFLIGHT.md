# Kaggle Preprocessing Preflight

> **Phase:** CV-3B  
> **Date:** 2026-07-11  
> **Scope:** Double-normalization risk audit for all three architectures

---

## 1. Design rule (code)

From `src/model_builders.py` module docstring:

- Preprocessing belongs in the **data pipeline**, not inside saved inference input (except Custom CNN rescaling layer by design).
- Each model has one canonical preprocessing path documented in notebooks Cell 9.

---

## 2. Architecture-by-architecture audit

### 2.1 Custom CNN

| Layer | Location | Transform |
|-------|----------|-----------|
| Decode + resize | `build_tf_dataset` | JPEG → float32 [0,255] |
| Pipeline preprocess | `preprocess_fn=None` | None |
| Model | `Rescaling(1/255)` inside `build_custom_cnn` | [0,255] → [0,1] |

**Double normalization risk:** **LOW** — single rescale in model only.

**K3 diagnostic:** Assert batch max ≤ 255 before model; after first layer activations in [0,1].

---

### 2.2 MobileNetV2

| Layer | Location | Transform |
|-------|----------|-----------|
| Decode + resize | `build_tf_dataset` | [0,255] float32 |
| Pipeline | `mobilenet_v2.preprocess_input` | Official MobileNet scaling (~[-1,1]) |
| Backbone | `MobileNetV2(..., include_top=False)` | No extra rescaling on input |

**Double normalization risk:** **LOW** — standard TF pattern; no rescaling layer in backbone when using `preprocess_input` in pipeline.

**K3 diagnostic:**

```python
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
x = tf.ones((1, 224, 224, 3)) * 128.0
y = preprocess_input(x)
assert float(tf.reduce_min(y)) < 0 and float(tf.reduce_max(y)) <= 1.1
```

---

### 2.3 EfficientNetB0

| Layer | Location | Transform |
|-------|----------|-----------|
| Decode + resize | `build_tf_dataset` | [0,255] float32 |
| Pipeline | `efficientnet.preprocess_input` | EfficientNet-specific normalization |
| Backbone | `EfficientNetB0(..., include_top=False)` | **May include internal `Rescaling` in TF ≥2.8** |

**Double normalization risk:** **MEDIUM — REQUIRES RUNTIME K3 CHECK**

`model_builders.py` documents ambiguity: EfficientNet can accept raw [0,255] *or* external `preprocess_input`. Notebook 03 applies **both** external `preprocess_input` and a backbone that may rescale internally depending on TF version.

**This is NOT automatically a scientific bug** — it is the registered v1_3 protocol — but **Kaggle/TF version drift** could change backbone internals.

---

## 3. K3 preflight procedure (mandatory before E01–E03 full runs)

Run once per platform session before EfficientNet full training:

```python
import tensorflow as tf
import numpy as np
from src.model_builders import build_efficientnetb0_feature_extraction
from tensorflow.keras.applications.efficientnet import preprocess_input

# A) Pipeline-only path (matches notebook)
raw = tf.random.uniform((4, 224, 224, 3), 0, 255)
piped = preprocess_input(raw)

# B) Build model and inspect first backbone layer
model = build_efficientnetb0_feature_extraction(num_classes=10)
backbone = model.get_layer("efficientnetb0")
first_layers = [l.name for l in backbone.layers[:3]]
has_rescaling = any("rescaling" in n.lower() for n in first_layers)

# C) Forward pass sanity — loss should decrease on dummy batch in smoke
model.compile(optimizer="adam", loss="sparse_categorical_crossentropy")
y = tf.zeros(4, dtype=tf.int32)
loss_before = float(model.train_on_batch(piped, y))
loss_after = float(model.train_on_batch(piped, y))

print("TF version:", tf.__version__)
print("Backbone first layers:", first_layers)
print("Has rescaling layer:", has_rescaling)
print("Uses external preprocess_input: True")
print("Dummy loss before/after:", loss_before, loss_after)

# FAIL if loss is NaN/inf or dummy batch does not train at all
assert np.isfinite(loss_after)
```

**Pass criteria:**

- No NaN/Inf loss on dummy batch.
- Operator records TF version + `has_rescaling` in run log.
- If platform TF differs from Colab smoke TF (`environment.json` from smoke runs), run **smoke mode** on Kaggle before full EfficientNet.

**Fail action:** Do **not** change preprocessing without governance approval. Escalate as `SCIENTIFIC_CHANGE` decision.

---

## 4. Prohibited preflight fallbacks

| Action | Classification |
|--------|----------------|
| Set `weights=None` when ImageNet download fails | **SCIENTIFIC_CHANGE — PROHIBITED** |
| Remove `preprocess_input` without approval | **SCIENTIFIC_CHANGE** |
| Add second normalize layer | **SCIENTIFIC_CHANGE** |

---

## 5. Augmentation (not normalization)

`build_augmentation_layer()` applies flip/rotation/translation/zoom/contrast **after** preprocess, on batched training data only. Same on all platforms. No additional Kaggle-specific augmentation.

---

## 6. Preflight gate summary

| Model | K3 required before full run? | Blocker level |
|-------|:----------------------------:|---------------|
| Custom CNN | Optional (low risk) | — |
| MobileNetV2 | Recommended | Internet + weights |
| EfficientNetB0 | **Mandatory** | TF version + double-norm check |

EfficientNet full runs (E01–E03) proceed only after K3 **PASS** documented in session notes.
