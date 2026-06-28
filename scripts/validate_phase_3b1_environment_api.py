#!/usr/bin/env python3
"""Phase 3B.1 — integration tests for capture_environment API and notebooks."""

from __future__ import annotations

import ast
import inspect
import json
import sys
from pathlib import Path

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


def test_reproducibility_integration() -> None:
    from src.reproducibility import capture_environment

    params = inspect.signature(capture_environment).parameters
    check("signature has dataset_slug", "dataset_slug" in params)
    check("signature has dataset_download_method", "dataset_download_method" in params)
    check("signature has split_seed", "split_seed" in params)

    env = capture_environment(
        dataset_slug="kaustubhb999/tomatoleaf",
        dataset_download_method="canonical_eda_manifests",
        split_seed=42,
    )
    check('env["dataset_slug"]', env["dataset_slug"] == "kaustubhb999/tomatoleaf")
    check(
        'env["dataset_download_method"]',
        env["dataset_download_method"] == "canonical_eda_manifests",
    )
    check('env["split_seed"]', env["split_seed"] == 42)

    serialized = json.dumps(env)
    check("environment JSON serializable", len(serialized) > 0)


def test_training_utils_reexport() -> None:
    from src.training_utils import capture_environment as tu_capture

    sig = inspect.signature(tu_capture)
    check(
        "training_utils re-exports canonical signature",
        set(sig.parameters) >= {"dataset_slug", "dataset_download_method", "split_seed"},
    )


def test_notebook(nb_path: Path) -> None:
    import nbformat

    nb = nbformat.read(nb_path, as_version=4)
    nbformat.validate(nb)

    code_cells = [c for c in nb.cells if c.cell_type == "code"]
    all_src = "\n".join(c.source for c in nb.cells)

    for i, cell in enumerate(code_cells):
        if cell.get("execution_count") is not None:
            check(f"{nb_path.name} exec_count cell {i}", False, "must be None")
            return
        if cell.get("outputs"):
            check(f"{nb_path.name} outputs cell {i}", False, "must be empty")
            return
        lines = [
            line
            for line in cell.source.splitlines()
            if not line.lstrip().startswith(("!", "%%", "%"))
        ]
        try:
            ast.parse("\n".join(lines))
        except SyntaxError as exc:
            check(f"{nb_path.name} AST cell {i}", False, str(exc))
            return

    check(f"{nb_path.name} nbformat+AST", True)
    check(f"{nb_path.name} no utcnow()", "utcnow()" not in all_src)
    check(
        f"{nb_path.name} early API validation",
        "Incompatible capture_environment API" in all_src,
    )
    check(
        f"{nb_path.name} imports reproducibility",
        "import src.reproducibility" in all_src,
    )
    check(
        f"{nb_path.name} timezone-aware UTC timestamp",
        "_dt.datetime.now(_dt.timezone.utc)" in all_src,
    )
    check(
        f"{nb_path.name} failure finalization",
        "INCOMPLETE_SMOKE_RUN" in all_src or "mark_run_failed" in all_src,
    )


def main() -> int:
    print("[ Integration: src.reproducibility ]")
    test_reproducibility_integration()

    print("\n[ Re-export: src.training_utils ]")
    test_training_utils_reexport()

    print("\n[ Notebooks v1_1 ]")
    for name in (
        "01_custom_cnn_v1_1.ipynb",
        "02_mobilenetv2_v1_1.ipynb",
        "03_efficientnetb0_v1_1.ipynb",
    ):
        path = PROJECT_ROOT / "notebooks" / name
        if not path.exists():
            check(f"{name} exists", False, "file missing")
            continue
        test_notebook(path)

    print("\n" + "=" * 60)
    print(f"TOTAL: PASS {PASS}  FAIL {FAIL}")
    print("=" * 60)
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
