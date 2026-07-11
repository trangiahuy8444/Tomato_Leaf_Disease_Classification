# REVISION_REPORT.md

**Date:** 2026-07-10  
**Deck:** `reports/final_presentation/cv_transfer_learning_v1/`  
**Revision type:** Audit-and-revision pass (progress presentation)

---

## Summary

| Metric | Before | After |
|--------|--------|-------|
| Total PDF pages | 43 | **32** |
| Main presentation frames | 41 | **19** |
| Appendix / backup frames | 1 (refs only) | **12** + references |
| Slides with PENDING tables | 4 | **0** (main deck) |
| EDA slides in main deck | 15 | **3** |

**Official full-mode results used:** None (`RESULT_REGISTRY.md` scientific table empty).

---

## Files created

| File | Purpose |
|------|---------|
| `PRESENTATION_AUDIT.md` | Pre-revision slide/science/visual audit |
| `FIGURE_PIPELINE_AUDIT.md` | Notebook/figure pipeline audit |
| `speaker_notes.md` | 12–15 min script (replaces ad-hoc notes alignment) |
| `REVISION_REPORT.md` | This report |
| `build/slides_png/slide-*.png` | Per-page render (32 pages) |
| `build/verification/contact_sheet.png` | Visual QA contact sheet |
| `build/verification/main.txt` | `pdftotext` extraction |

---

## Files changed

| File | Change |
|------|--------|
| `slides/01-intro.tex` | 4 → 2 frames; merged problem + central question |
| `slides/02-dataset.tex` | 15 → 3 frames (overview, integrity, canonical+figure) |
| `slides/03-method.tex` | 7 → 4 frames (framework, CNN, TL, rationale) |
| `slides/04-experiment.tex` | 4 → 2 frames (pipeline, experimental design) |
| `slides/05-results.tex` | 6 → 3 frames; removed PENDING grids |
| `slides/06-conclusion.tex` | 4 → 3 frames; added defensible conclusion |
| `slides/99-backup.tex` | Expanded appendix (EDA detail, samples, hyperparams) |
| `main.tex` | `\appendix` before backup |
| `src/visualization_utils.py` | `presentation_mode`, short labels; removed lesion circle |
| `notebooks/presentation_figures.ipynb` | `presentation_mode=True` for distribution plots |
| Regenerated PNGs under `images/` | Improved label readability; fixed pipeline figure |

---

## Slides removed from main deck

- Detailed EDA sequence (slides 7–11, 14, 16, 18–21 pre-revision)
- Separate MobileNetV2 / EfficientNetB0 config tables
- Four PENDING-only result slides (tables + confusion placeholder)
- Standalone “Hướng phát triển” (moved to appendix)

---

## Slides merged

| New slide | Merged from |
|-----------|-------------|
| Phát biểu bài toán & câu hỏi trung tâm | Problem figure + đặc tả + thách thức |
| Toàn vẹn dữ liệu | EDA flow + duplicates + leakage + manifest |
| Tập canonical & phân bố lớp | Summary table + split distribution figure |
| Transfer Learning hai giai đoạn | TL diagram + TL bullets |
| Pipeline end-to-end | Pipeline TikZ + numbered stages |
| Thiết kế thực nghiệm & công bằng | Training table + fairness + locked design |
| Khung phân tích sau full-mode | Metrics + planned analyses (no fake numbers) |

---

## Scientific statements corrected

| Item | Fix |
|------|-----|
| EDA notebook version | `v3_1_1` / run `v3_1_1_20260626T064606Z` (was `v3` on one slide) |
| Problem figure | Removed red circle / “vùng đốm” (classification-only story) |
| TL performance claims | Softened “chắc chắn tốt hơn”; explicit “chưa có kết quả full-mode” |
| RQ3 reference | Removed from rationale slide |
| Smoke metrics | Mentioned only as excluded validation, never as results |
| Augmentation | Confirmed aligned with `TRAINING_PROTOCOL_v1.md` §6 |

---

## Figure pipeline changes

- **Canonical notebook:** `notebooks/presentation_figures.ipynb`
- **Deprecated:** `notebooks/presentation_problem_statement_figure.ipynb` (documented in `FIGURE_PIPELINE_AUDIT.md`)
- Added `_short_class_display_name()` and `presentation_mode=True` for slide-readable charts
- Regenerated all presentation PNGs from canonical manifests (no local raw dataset)

---

## Build commands

```bash
cd reports/final_presentation/cv_transfer_learning_v1

# Figures (from repo root)
python3 -c "..."  # or run notebooks/presentation_figures.ipynb

# PDF
xelatex -interaction=nonstopmode -output-directory=build main.tex
BIBINPUTS=.:build: bibtex build/main
xelatex -interaction=nonstopmode -output-directory=build main.tex
xelatex -interaction=nonstopmode -output-directory=build main.tex

# Visual QA
pdftoppm -png -r 150 build/main.pdf build/slides_png/slide
pdftotext build/main.pdf build/verification/main.txt
```

---

## Verification results

| Check | Status |
|-------|--------|
| LaTeX compile | **PASS** (32 pages, `build/main.pdf` ~5.4 MB) |
| Bibliography | **PASS** (after `bibtex build/main`) |
| `PENDING` / `TODO` / `FIXME` in main slides 01–06 | **PASS** (none) |
| `pdftotext` search for PENDING | **PASS** (none) |
| Smoke metrics as scientific results | **PASS** (none) |
| Dataset counts vs canonical | **PASS** (10,853 / 7,596 / 1,628 / 1,629 / 9,822 / 147) |
| Page renders | **PASS** (32 PNGs) |
| Contact sheet | **PASS** (`build/verification/contact_sheet.png`) |
| Minor overfull boxes | **WARN** (3 overfull in log — intro figure, appendix sample; acceptable) |
| Visual inspection | **PASS** (contact sheet reviewed; main deck readable, no PENDING grids) |

---

## Unresolved blockers

1. **No official full-mode training artifacts** — results section remains framework-only by design.
2. **Raw dataset not in local repo** — sample images and problem figure use manifest/contact-sheet fallback until Colab regeneration with `DATASET_ROOT`.
3. **`latexmk` + `xdvipdfmx`** intermittently fails in this environment; use `xelatex` loop documented above.

---

## Official full-mode results

**Not found.** No entries in `RESULT_REGISTRY.md` scientific results table. No full-mode metrics used in this revision.
