# Slide Beamer — Custom CNN (template HCMUE)

Slide báo cáo giải pháp `01_custom_cnn`, dùng theme Beamer HCMUE.

## Cấu trúc

```text
presentation_custom_cnn/
├── main.tex / main.pdf
├── beamerthemeHCMUE_Theme.sty
├── sections/ (01–04)
├── HCMUE/ (logo, font)
└── images/project/
```

Kịch bản chi tiết: `../proposed_solution/presentation_custom_cnn.md` (v2)

## Biên dịch

```bash
cd reports/presentation_custom_cnn
latexmk -pdf main.tex
```

Yêu cầu: XeLaTeX + TeX Live.

## Slide (17 trang)

| Phần | Slide |
|---|---|
| Bìa + Mục lục | 1–2 |
| Bài toán & Custom CNN | 3–4 |
| **EDA (7 bước, chi tiết)** | 5–10 |
| Model & pipeline | 11–14 |
| Kết quả & kết luận | 15–18 |

v2 (2026-06-27): tách slide EDA/model để tránh tràn chữ; font 11pt; margin 9mm.
