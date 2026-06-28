# environment_local_notes.md

## Mục đích

Ghi minh bạch sự khác biệt giữa "môi trường local" mà người dùng vận hành
trên máy thật (conda env `ML`) và "môi trường local" mà Claude (trợ lý AI)
có quyền truy cập khi soạn dự án này.

## Môi trường của người dùng (trên máy thật)

Theo yêu cầu dự án, trước khi dùng môi trường local, người dùng nên tự
kiểm tra trên máy mình:

```bash
conda activate ML
python --version
which python
```

Môi trường `ML` chỉ nên dùng cho các tác vụ nhẹ: mở/soạn notebook bằng
Jupyter, kiểm tra cú pháp, biên dịch LaTeX, không dùng để tải dataset đầy
đủ hoặc huấn luyện mô hình. Không tự nâng/hạ cấp hoặc gỡ package trong env
này (theo yêu cầu của người dùng).

## Môi trường thực thi của Claude (sandbox)

Claude **không có quyền truy cập terminal thật của máy người dùng**. Các
hành động "local" mà Claude thực hiện (tạo file, kiểm tra JSON, kiểm tra cú
pháp Python tĩnh, biên dịch LaTeX) chạy trong một sandbox Linux (Ubuntu)
cách ly:

* Python hệ thống: 3.10.12 (`/usr/bin/python3`), **không phải** conda env
  `ML` của người dùng.
* Không có `conda` trong sandbox này.
* Không có TensorFlow/Keras cài sẵn — và sẽ **không được cài** để chạy
  training, vì sandbox này cũng tuyệt đối không dùng để huấn luyện.
* Có sẵn: `pdflatex`, `xelatex`, `latexmk`, font Noto/DejaVu (đủ hỗ trợ
  tiếng Việt qua XeLaTeX) — dùng để biên dịch báo cáo/slide LaTeX.

## Ý nghĩa thực tiễn

* Khi tài liệu dự án nói "đã kiểm tra cú pháp Python" hoặc "đã kiểm tra
  JSON hợp lệ", điều đó được thực hiện trong sandbox của Claude, **không**
  phải trong env `ML` thật của người dùng.
* Người dùng nên tự xác nhận lại trong env `ML` thật trước khi mở notebook
  bằng Jupyter local (chỉ xem/soạn), và chỉ chạy training/inference đầy đủ
  trên Google Colab theo đúng quy tắc của dự án (xem
  `00_governance/EXPERIMENT_RULES.md`).
* Việc biên dịch PDF (LaTeX/Beamer) trong dự án này được thực hiện trong
  sandbox của Claude, kết quả là PDF thật (không phải mô tả), nhưng việc
  này không liên quan đến huấn luyện mô hình nên không vi phạm quy tắc
  "không thực nghiệm trên local".
