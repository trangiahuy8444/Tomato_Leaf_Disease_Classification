"""reproducibility.py — Thiết lập seed và ghi nhận môi trường chạy thật.

Dùng trong `notebooks/00_dataset_eda.ipynb` (cho việc chia split) và sẽ được
tái sử dụng ở notebook 01-03 (Giai đoạn 3B, huấn luyện 3 seed). Nguyên tắc
bắt buộc (xem 00_governance/EXPERIMENT_RULES.md, Mục 3 và 6):

* KHÔNG bịa giá trị môi trường. Nếu không đọc được (ví dụ không có GPU, chưa
  cài TensorFlow), ghi `None`/`null` và cảnh báo rõ — không suy diễn hoặc
  điền giá trị "hợp lý".
* `capture_environment()` chỉ đọc thông tin thật từ runtime đang chạy nó.
  Khi chạy trong sandbox local của Claude (không có Colab, không có GPU,
  không có TensorFlow), kết quả trả về phản ánh đúng sandbox đó — KHÔNG đại
  diện cho môi trường Colab thật mà người dùng sẽ chạy notebook.
"""

from __future__ import annotations

import json
import os
import platform
import random
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Optional


def set_global_seed(seed: int) -> None:
    """Đặt seed cho `random` và `numpy` (nếu có), và TensorFlow (nếu có).

    An toàn khi TensorFlow/numpy chưa được cài (ví dụ khi chạy kiểm tra cú
    pháp nhẹ trên local) — chỉ set seed cho thư viện thực sự import được.
    """
    random.seed(seed)

    try:
        import numpy as np

        np.random.seed(seed)
    except ImportError:
        pass

    try:
        import tensorflow as tf

        tf.random.set_seed(seed)
    except ImportError:
        pass


def _safe_version(module_name: str) -> Optional[str]:
    """Trả về __version__ của module nếu import được, ngược lại None.
    Không bịa số phiên bản."""
    try:
        module = __import__(module_name)
        return getattr(module, "__version__", None)
    except ImportError:
        return None


def _detect_gpu_name() -> Optional[str]:
    """Thử lấy tên GPU thật qua TensorFlow; trả None nếu không có GPU hoặc
    không import được TensorFlow. KHÔNG bịa tên GPU."""
    try:
        import tensorflow as tf

        gpus = tf.config.list_physical_devices("GPU")
        if not gpus:
            return None
        try:
            details = tf.config.experimental.get_device_details(gpus[0])
            name = details.get("device_name")
            if name:
                return name
        except Exception:
            pass
        return gpus[0].name
    except ImportError:
        return None


def _detect_colab_runtime() -> bool:
    """True nếu đang chạy trong Google Colab thật (import google.colab thành
    công), False nếu không — không suy đoán bằng cách khác."""
    try:
        import google.colab  # noqa: F401

        return True
    except ImportError:
        return False


def capture_environment(
    *,
    dataset_slug: str,
    dataset_download_method: str,
    split_seed: int,
) -> Dict[str, Any]:
    """Ghi nhận environment.json — chỉ dùng giá trị đọc được thật từ runtime
    hiện tại của lệnh gọi này. Mọi trường không đọc được => None.

    Tham số `dataset_slug`, `dataset_download_method`, `split_seed` được
    truyền vào từ notebook (lấy từ `src.config`) để environment.json tự chứa
    đủ thông tin tái lập, không cần đối chiếu file khác.
    """
    cuda_visible = os.environ.get("CUDA_VISIBLE_DEVICES")

    env: Dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "tensorflow_version": _safe_version("tensorflow"),
        "keras_version": _safe_version("keras"),
        "numpy_version": _safe_version("numpy"),
        "pandas_version": _safe_version("pandas"),
        "scikit_learn_version": _safe_version("sklearn"),
        "gpu_name": _detect_gpu_name(),
        "cuda_visible": cuda_visible if cuda_visible is not None else None,
        "colab_runtime": _detect_colab_runtime(),
        "dataset_slug": dataset_slug,
        "dataset_download_method": dataset_download_method,
        "split_seed": split_seed,
    }
    return env


def write_environment_json(env: Dict[str, Any], output_path) -> None:
    """Ghi environment.json ra đĩa, định dạng dễ đọc (indent=2)."""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(env, f, ensure_ascii=False, indent=2)


def warn_missing_environment_fields(env: Dict[str, Any]) -> list:
    """Trả về danh sách các trường đang là None trong environment.json, để
    notebook in cảnh báo rõ ràng (ví dụ: 'CHƯA chạy trên Colab thật, gpu_name
    = None') thay vì âm thầm bỏ qua."""
    return [key for key, value in env.items() if value is None]


if __name__ == "__main__":
    set_global_seed(42)
    env = capture_environment(
        dataset_slug="kaustubhb999/tomatoleaf",
        dataset_download_method="kaggle_api",
        split_seed=42,
    )
    missing = warn_missing_environment_fields(env)
    print(json.dumps(env, ensure_ascii=False, indent=2))
    if missing:
        print(
            "CẢNH BÁO — các trường sau là None trong môi trường hiện tại "
            f"(có thể do đây không phải Colab thật): {missing}"
        )
