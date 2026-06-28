"""model_builders.py — Model construction for all three architectures.

Builds Custom CNN, MobileNetV2, and EfficientNetB0 models.
All models output a 10-class softmax classifier.

KHÔNG import TensorFlow ở module level.

Preprocessing notes (TRAINING_PROTOCOL_v1.md §4):
- Input resolution: 224×224×3 for all models.
- Model-specific preprocessing must be applied in the data pipeline, not inside
  the model, to keep the saved model's input compatible with raw pixel data.
- Custom CNN: expects rescaled [0,1] input via a Rescaling layer inside the model.
- MobileNetV2: expects preprocess_input from tf.keras.applications.mobilenet_v2.
- EfficientNetB0: expects preprocess_input from tf.keras.applications.efficientnet.
  (EfficientNet includes its own preprocessing; passing raw [0,255] is also valid
   for newer TF versions — document the approach used explicitly.)
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

NUM_CLASSES = 10
IMAGE_SIZE = (224, 224)
INPUT_SHAPE = (224, 224, 3)


# ---------------------------------------------------------------------------
# Custom CNN
# ---------------------------------------------------------------------------

def build_custom_cnn(
    num_classes: int = NUM_CLASSES,
    input_shape: Tuple[int, int, int] = INPUT_SHAPE,
    dropout_rate: float = 0.4,
) -> "tf.keras.Model":
    """Build the Custom CNN architecture.

    Architecture (documented per TRAINING_PROTOCOL_v1.md §9):
    - Input rescaling [0,255] → [0,1]
    - Conv block 1: Conv2D(32, 3×3, same) → BN → ReLU → MaxPool(2×2)
    - Conv block 2: Conv2D(64, 3×3, same) → BN → ReLU → MaxPool(2×2)
    - Conv block 3: Conv2D(128, 3×3, same) → BN → ReLU → MaxPool(2×2)
    - Conv block 4: Conv2D(256, 3×3, same) → BN → ReLU → MaxPool(2×2)
    - GlobalAveragePooling2D
    - Dense(256) → BN → ReLU → Dropout(dropout_rate)
    - Dense(num_classes, softmax)

    Parameter count is measured at runtime, not preregistered.
    """
    import tensorflow as tf  # noqa: PLC0415

    inputs = tf.keras.Input(shape=input_shape, name="input_image")
    x = tf.keras.layers.Rescaling(1.0 / 255.0, name="rescaling")(inputs)

    for filters, block_idx in [(32, 1), (64, 2), (128, 3), (256, 4)]:
        x = tf.keras.layers.Conv2D(
            filters, (3, 3), padding="same",
            name=f"block{block_idx}_conv",
        )(x)
        x = tf.keras.layers.BatchNormalization(name=f"block{block_idx}_bn")(x)
        x = tf.keras.layers.Activation("relu", name=f"block{block_idx}_relu")(x)
        x = tf.keras.layers.MaxPooling2D((2, 2), name=f"block{block_idx}_pool")(x)

    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.Dense(256, name="classifier_dense")(x)
    x = tf.keras.layers.BatchNormalization(name="classifier_bn")(x)
    x = tf.keras.layers.Activation("relu", name="classifier_relu")(x)
    x = tf.keras.layers.Dropout(dropout_rate, name="classifier_dropout")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="custom_cnn")
    return model


# ---------------------------------------------------------------------------
# MobileNetV2
# ---------------------------------------------------------------------------

def build_mobilenetv2_feature_extraction(
    num_classes: int = NUM_CLASSES,
    input_shape: Tuple[int, int, int] = INPUT_SHAPE,
    dropout_rate: float = 0.4,
) -> "tf.keras.Model":
    """Build MobileNetV2 for Stage 1 (frozen backbone, classifier head only).

    The backbone is initialized with ImageNet weights. All backbone layers
    are frozen. Only the new classifier head is trainable.

    Input preprocessing: apply mobilenet_v2.preprocess_input in the data pipeline
    (scales [0,255] to [-1,1]).
    """
    import tensorflow as tf  # noqa: PLC0415
    from tensorflow.keras.applications import MobileNetV2  # noqa: PLC0415
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input  # noqa: PLC0415,F401

    base = MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights="imagenet",
    )
    base.trainable = False

    inputs = tf.keras.Input(shape=input_shape, name="input_image")
    x = base(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.Dropout(dropout_rate, name="classifier_dropout")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="mobilenetv2")
    return model


def unfreeze_mobilenetv2_top(
    model: "tf.keras.Model",
    num_layers_to_unfreeze: int = 30,
) -> "tf.keras.Model":
    """Unfreeze the top N layers of the MobileNetV2 backbone for fine-tuning.

    Args:
        model: The model returned by build_mobilenetv2_feature_extraction.
        num_layers_to_unfreeze: Number of backbone layers (from the top) to unfreeze.
            Fixed before test evaluation per TRAINING_PROTOCOL_v1.md §8.

    Returns:
        The model with updated trainable flags (in-place modification, also returned).
    """
    base = model.get_layer("mobilenetv2_1.00_224")
    base.trainable = True
    total_layers = len(base.layers)
    freeze_until = total_layers - num_layers_to_unfreeze
    for layer in base.layers[:freeze_until]:
        layer.trainable = False
    print(
        f"[model_builders] MobileNetV2 fine-tune: "
        f"{num_layers_to_unfreeze}/{total_layers} backbone layers unfrozen."
    )
    return model


# ---------------------------------------------------------------------------
# EfficientNetB0
# ---------------------------------------------------------------------------

def build_efficientnetb0_feature_extraction(
    num_classes: int = NUM_CLASSES,
    input_shape: Tuple[int, int, int] = INPUT_SHAPE,
    dropout_rate: float = 0.4,
) -> "tf.keras.Model":
    """Build EfficientNetB0 for Stage 1 (frozen backbone, classifier head only).

    The backbone is initialized with ImageNet weights. All backbone layers
    are frozen. Only the new classifier head is trainable.

    Input preprocessing: apply efficientnet.preprocess_input in the data pipeline.
    For TF >= 2.8, EfficientNet can also accept raw [0,255] input (the model
    includes a Rescaling layer). The notebook must document which approach is used.
    """
    import tensorflow as tf  # noqa: PLC0415
    from tensorflow.keras.applications import EfficientNetB0  # noqa: PLC0415

    base = EfficientNetB0(
        input_shape=input_shape,
        include_top=False,
        weights="imagenet",
    )
    base.trainable = False

    inputs = tf.keras.Input(shape=input_shape, name="input_image")
    x = base(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.Dropout(dropout_rate, name="classifier_dropout")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="efficientnetb0")
    return model


def unfreeze_efficientnetb0_top(
    model: "tf.keras.Model",
    num_layers_to_unfreeze: int = 30,
) -> "tf.keras.Model":
    """Unfreeze the top N layers of the EfficientNetB0 backbone for fine-tuning.

    Args:
        model: The model from build_efficientnetb0_feature_extraction.
        num_layers_to_unfreeze: Fixed before test evaluation.
    """
    base = model.get_layer("efficientnetb0")
    base.trainable = True
    total_layers = len(base.layers)
    freeze_until = total_layers - num_layers_to_unfreeze
    for layer in base.layers[:freeze_until]:
        layer.trainable = False
    print(
        f"[model_builders] EfficientNetB0 fine-tune: "
        f"{num_layers_to_unfreeze}/{total_layers} backbone layers unfrozen."
    )
    return model


def unfreeze_efficientnetb0_all(model: "tf.keras.Model") -> "tf.keras.Model":
    """Unfreeze the entire EfficientNetB0 backbone (BN layers stay in inference mode)."""
    import tensorflow as tf  # noqa: PLC0415

    base = model.get_layer("efficientnetb0")
    base.trainable = True
    for layer in base.layers:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False
    print("[model_builders] EfficientNetB0 fine-tune: all backbone layers unfrozen (BN frozen).")
    return model


def apply_finetune_unfreeze(
    model: "tf.keras.Model",
    model_name: str,
    fine_tune_at: Any,
) -> "tf.keras.Model":
    """Apply preregistered fine-tuning unfreeze policy from training config."""
    if model_name == "mobilenetv2":
        return unfreeze_mobilenetv2_top(model, num_layers_to_unfreeze=int(fine_tune_at))
    if model_name == "efficientnetb0":
        if fine_tune_at == "all":
            return unfreeze_efficientnetb0_all(model)
        return unfreeze_efficientnetb0_top(
            model, num_layers_to_unfreeze=int(fine_tune_at)
        )
    raise ValueError(f"Fine-tuning not supported for model {model_name!r}")


# ---------------------------------------------------------------------------
# Model info utilities
# ---------------------------------------------------------------------------

def extract_parameter_counts(model: "tf.keras.Model") -> Dict[str, int]:
    """Count parameters from the live Keras model trainable/non-trainable weights."""
    total = int(model.count_params())
    trainable = sum(
        int(p.numpy().size) if hasattr(p, "numpy") else p.shape.num_elements()
        for p in model.trainable_weights
    )
    non_trainable = total - trainable
    return {
        "total_params": total,
        "trainable_params": trainable,
        "non_trainable_params": non_trainable,
    }


def assemble_parameter_count_report(
    model_name: str,
    stage1_counts: Dict[str, int],
    finetune_counts: Optional[Dict[str, int]] = None,
) -> Dict[str, Any]:
    """Build the stage-specific parameter_count.json schema."""
    report: Dict[str, Any] = {
        "model_name": model_name,
        "total_params": stage1_counts["total_params"],
        "stage1_trainable_params": stage1_counts["trainable_params"],
        "stage1_non_trainable_params": stage1_counts["non_trainable_params"],
    }
    if finetune_counts is not None:
        report["finetune_trainable_params"] = finetune_counts["trainable_params"]
        report["finetune_non_trainable_params"] = finetune_counts["non_trainable_params"]
    else:
        report["finetune_trainable_params"] = None
        report["finetune_non_trainable_params"] = None
    return report


def get_model_info(model: "tf.keras.Model") -> Dict:
    """Return parameter count and trainable parameter count (legacy helper)."""
    counts = extract_parameter_counts(model)
    return {
        "model_name": model.name,
        "total_params": counts["total_params"],
        "trainable_params": counts["trainable_params"],
        "non_trainable_params": counts["non_trainable_params"],
    }


def save_model_summary(model: "tf.keras.Model", output_path: "Path") -> None:
    """Save model.summary() output as a text file."""
    lines = []
    model.summary(print_fn=lambda line: lines.append(line))
    from pathlib import Path
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")
    print(f"[model_builders] Model summary saved to {output_path}")
