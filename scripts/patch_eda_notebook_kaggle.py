#!/usr/bin/env python3
"""PATH_PORTABILITY_ONLY — Kaggle support for 00_dataset_eda_v3_1_1.ipynb."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB_PATH = ROOT / "notebooks" / "00_dataset_eda_v3_1_1.ipynb"

CELL4 = '''from pathlib import Path


def _detect_execution_platform() -> str:
    """Return 'kaggle', 'colab', or 'local'."""
    if Path("/kaggle/input").exists():
        return "kaggle"
    try:
        import google.colab  # noqa: F401
        return "colab"
    except ImportError:
        return "local"


EXECUTION_PLATFORM = _detect_execution_platform()
print(f"EXECUTION_PLATFORM: {EXECUTION_PLATFORM}")

# Colab: mount Google Drive. Kaggle/local: working directory only.
USE_GOOGLE_DRIVE = EXECUTION_PLATFORM == "colab"

PREFERRED_DRIVE_MOUNTPOINT = Path("/content/drive")
PROJECT_FOLDER_NAME = "Tomato_Leaf_Disease_Classification"

if EXECUTION_PLATFORM == "kaggle":
    LOCAL_PROJECT_ROOT = Path("/kaggle/working") / PROJECT_FOLDER_NAME
elif EXECUTION_PLATFORM == "colab":
    LOCAL_PROJECT_ROOT = Path("/content") / PROJECT_FOLDER_NAME
else:
    LOCAL_PROJECT_ROOT = Path.cwd() / PROJECT_FOLDER_NAME

DATASET_SLUG = "kaustubhb999/tomatoleaf"

# Kaggle only — override if auto-detect fails (see Input panel slug).
# Examples:
#   Path("/kaggle/input/tomatoleaf")
#   Path("/kaggle/input/tomato-leaf-disease-detection/tomato")
KAGGLE_INPUT_DATASET_ROOT = None

SPLIT_SEED = 42
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15
'''

CELL23 = '''import os
import shutil
import subprocess


def _dataset_root_ready() -> bool:
    try:
        data_utils.discover_dataset_root(RAW_DATASET_DIR)
        return True
    except (FileNotFoundError, ValueError):
        return False


def _find_kaggle_attached_package_root() -> Path:
    """Auto-detect presplit/flat package root from attached Kaggle Input."""
    if KAGGLE_INPUT_DATASET_ROOT is not None:
        custom = Path(KAGGLE_INPUT_DATASET_ROOT)
        if not custom.exists():
            raise FileNotFoundError(
                f"KAGGLE_INPUT_DATASET_ROOT khong ton tai: {custom}"
            )
        return data_utils.discover_dataset_root(custom)

    input_root = Path("/kaggle/input")
    if not input_root.is_dir():
        raise FileNotFoundError("/kaggle/input khong ton tai - hay Add Input dataset.")

    candidates = []
    for ds_dir in sorted(input_root.iterdir()):
        if not ds_dir.is_dir() or ds_dir.name.startswith("."):
            continue
        candidates.append(ds_dir)
        tomato_sub = ds_dir / "tomato"
        if tomato_sub.is_dir():
            candidates.append(tomato_sub)

    for candidate in candidates:
        try:
            return data_utils.discover_dataset_root(candidate)
        except (FileNotFoundError, ValueError):
            continue

    raise FileNotFoundError(
        "Khong tim thay dataset hop le trong /kaggle/input/. "
        "Hay Add Input (vd. kaustubhb999/tomatoleaf) hoac dat "
        "KAGGLE_INPUT_DATASET_ROOT trong cell cau hinh."
    )


def _stage_kaggle_input_to_raw_dataset(pkg_root: Path) -> None:
    """Copy attached Kaggle images into RAW_DATASET_DIR/tomato (Colab layout)."""
    dest = RAW_DATASET_DIR / "tomato"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not directory_is_empty(dest):
        log(f"Buoc 4: RAW_DATASET_DIR da co du lieu tai {dest} - bo qua copy.")
        return
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(pkg_root, dest)
    log(f"Buoc 4: da copy Kaggle Input {pkg_root} -> {dest}")


if _dataset_root_ready():
    DATASET_DOWNLOAD_METHOD = "skipped_already_present"
    log("Buoc 4: phat hien dataset da ton tai san trong RAW_DATASET_DIR - bo qua tai lai (idempotent).")
elif EXECUTION_PLATFORM == "kaggle":
    _pkg_root = _find_kaggle_attached_package_root()
    _stage_kaggle_input_to_raw_dataset(_pkg_root)
    if not _dataset_root_ready():
        raise RuntimeError(
            "Sau khi copy Kaggle Input, discover_dataset_root(RAW_DATASET_DIR) van that bai. "
            f"Kiem tra KAGGLE_INPUT_DATASET_ROOT hoac cau truc thu muc Input."
        )
    DATASET_DOWNLOAD_METHOD = "kaggle_input_attached"
    log(f"Buoc 4: su dung Kaggle Input dataset (package root: {_pkg_root}).")
else:
    kaggle_json_path = Path.home() / ".kaggle" / "kaggle.json"
    if not kaggle_json_path.exists():
        try:
            from google.colab import userdata

            os.environ["KAGGLE_USERNAME"] = userdata.get("KAGGLE_USERNAME")
            os.environ["KAGGLE_KEY"] = userdata.get("KAGGLE_KEY")
            log("Buoc 4: lay xac thuc Kaggle tu Colab Secrets (KAGGLE_USERNAME/KAGGLE_KEY).")
        except Exception:
            print(
                "Khong tim thay kaggle.json hoac Colab Secrets. Vui long tai file "
                "kaggle.json len (Kaggle -> Account -> Settings -> API -> "
                "Create New Token)."
            )
            from google.colab import files

            uploaded = files.upload()
            kaggle_json_path.parent.mkdir(parents=True, exist_ok=True)
            for fname, content in uploaded.items():
                if fname.endswith("kaggle.json"):
                    kaggle_json_path.write_bytes(content)
            kaggle_json_path.chmod(0o600)
            log("Buoc 4: da nhan kaggle.json qua upload thu cong.")

    log(f"Buoc 4: bat dau tai dataset Kaggle '{DATASET_SLUG}' vao {RAW_DATASET_DIR} ...")
    result = subprocess.run(
        ["kaggle", "datasets", "download", "-d", DATASET_SLUG, "-p", str(RAW_DATASET_DIR), "--unzip"],
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError(
            "Tai dataset Kaggle that bai - kiem tra lai kaggle.json/Colab Secrets va "
            f"DATASET_SLUG. Loi: {result.stderr}"
        )
    DATASET_DOWNLOAD_METHOD = "kaggle_api"
    log("Buoc 4: tai dataset Kaggle hoan tat.")
'''

CELL3_MD = """## Cell cấu hình duy nhất

Đây là **cell duy nhất cần sửa** nếu muốn đổi cấu hình. Mọi cell khác trong
notebook đọc lại các biến này.

**Nền tảng (tự nhận diện):**

| `EXECUTION_PLATFORM` | `USE_GOOGLE_DRIVE` | `LOCAL_PROJECT_ROOT` |
|---|---|---|
| `kaggle` | `False` | `/kaggle/working/Tomato_Leaf_Disease_Classification` |
| `colab` | `True` | `/content/Tomato_Leaf_Disease_Classification` |
| `local` | `False` | `./Tomato_Leaf_Disease_Classification` |

**Kaggle:** Add Input dataset ảnh (vd. `kaustubhb999/tomatoleaf` hoặc dataset có
`tomato/train`, `tomato/val`). Bước 4 tự copy từ `/kaggle/input/...` — không cần
`kaggle.json`. Nếu auto-detect sai, đặt `KAGGLE_INPUT_DATASET_ROOT`.

**Colab:** giữ `DATASET_SLUG`; Bước 4 tải qua Kaggle API nếu chưa có trong
`raw_dataset/`.
"""

CELL8_MD = """## Bước 3 — Mount Google Drive an toàn, idempotent (Colab only)

> **Kaggle / local:** `USE_GOOGLE_DRIVE=False` tự động — bước này dùng
> `LOCAL_PROJECT_ROOT` (vd. `/kaggle/working/Tomato_Leaf_Disease_Classification`).

> **Lưu ý thứ tự**: Bước 2 (Reproducibility setup) được thực hiện **sau**
> phần nhúng module ở dưới — xem markdown "Bước 2" ngay trước cell import.

**Thao tác thủ công (Colab):** nếu `USE_GOOGLE_DRIVE = True`, Colab sẽ mở popup
xác thực Google — xác nhận quyền truy cập khi được hỏi.
"""

CELL22_MD = """## Bước 4 — Nạp dataset (idempotent)

| Nền tảng | Cách nạp |
|---|---|
| **Kaggle** | Copy từ Input đã gắn (`/kaggle/input/...`) → `raw_dataset/tomato/` |
| **Colab** | Kaggle API (`DATASET_SLUG`) nếu chưa có sẵn trong `raw_dataset/` |

**Kaggle:** Add Input trước khi Run All. Không cần `kaggle.json`.

**Colab:** nếu chưa có `kaggle.json`/Secrets, notebook sẽ yêu cầu upload token.
"""


def patch_cell61_zip_handoff(src: str) -> str:
    old = '''if not USE_GOOGLE_DRIVE:
    try:
        from google.colab import files

        files.download(str(ZIP_PATH))
        print("Da kich hoat tai ZIP CUOI ve may.")
    except ImportError:
        print(
            "Khong chay trong Colab thuc - bo qua tai ZIP tu dong. File ZIP "
            f"CUOI van nam tai: {ZIP_PATH}"
        )
else:
    print(
        f"USE_GOOGLE_DRIVE=True - artifact da nam san trong Google Drive tai "
        f"{MANIFEST_DIR}. File ZIP CUOI cung da duoc tao tai {ZIP_PATH} neu "
        "muon tai them."
    )'''

    new = '''if EXECUTION_PLATFORM == "kaggle":
    print(
        f"Kaggle: artifact da luu tai {ZIP_PATH}\\n"
        f"Manifests: {MANIFEST_DIR}\\n"
        "De persist: Save Version -> Output -> Create Dataset tu /kaggle/working/."
    )
elif not USE_GOOGLE_DRIVE:
    try:
        from google.colab import files

        files.download(str(ZIP_PATH))
        print("Da kich hoat tai ZIP CUOI ve may.")
    except ImportError:
        print(
            "Khong chay trong Colab thuc - bo qua tai ZIP tu dong. File ZIP "
            f"CUOI van nam tai: {ZIP_PATH}"
        )
else:
    print(
        f"USE_GOOGLE_DRIVE=True - artifact da nam san trong Google Drive tai "
        f"{MANIFEST_DIR}. File ZIP CUOI cung da duoc tao tai {ZIP_PATH} neu "
        "muon tai them."
    )'''
    if old not in src:
        raise RuntimeError("cell 61 zip handoff block not found")
    return src.replace(old, new)


def main() -> None:
    nb = json.loads(NB_PATH.read_text())
    nb["cells"][3]["source"] = CELL3_MD.splitlines(keepends=True)
    nb["cells"][4]["source"] = CELL4.splitlines(keepends=True)
    nb["cells"][8]["source"] = CELL8_MD.splitlines(keepends=True)
    nb["cells"][22]["source"] = CELL22_MD.splitlines(keepends=True)
    nb["cells"][23]["source"] = CELL23.splitlines(keepends=True)
    nb["cells"][61]["source"] = patch_cell61_zip_handoff(
        "".join(nb["cells"][61]["source"])
    ).splitlines(keepends=True)
    NB_PATH.write_text(json.dumps(nb, indent=2, ensure_ascii=False) + "\n")
    print(f"Patched {NB_PATH.name}")


if __name__ == "__main__":
    main()
