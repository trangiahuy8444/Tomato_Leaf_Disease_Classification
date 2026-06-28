# EXPERIMENT_RULES.md — Quy tắc thực thi thí nghiệm

## 1. Không thực nghiệm trên local

Tuyệt đối không thực hiện trên máy local (bao gồm môi trường conda `ML`):

* Tải toàn bộ dataset Tomato Leaf Disease.
* Huấn luyện (training) bất kỳ mô hình nào trong ba giải pháp.
* Fine-tuning mô hình.
* Chạy đánh giá test chính thức.
* Tạo số liệu thực nghiệm giả định rồi trình bày như kết quả thật.
* Chạy thử một phần rồi xem đó là kết quả chính thức.

Toàn bộ huấn luyện và đánh giá chính thức phải thực hiện trên **Google Colab**.

## 2. Việc được phép làm trên local

Sử dụng môi trường (`conda activate ML` trên máy người dùng, hoặc sandbox
thực thi của Claude — xem ghi chú minh bạch ở cuối file) chỉ cho tác vụ nhẹ:

* Tạo thư mục và file.
* Soạn notebook (viết code, không chạy training/inference nặng).
* Kiểm tra notebook đúng định dạng JSON.
* Kiểm tra cú pháp Python tĩnh (không huấn luyện, không tải dataset/weights lớn).
* Kiểm tra import nhẹ (không tải dataset hoặc trọng số mô hình lớn).
* Biên dịch LaTeX/Beamer.
* Kiểm tra liên kết giữa các file, kiểm tra Markdown, kiểm tra cấu trúc dự án.
* Tạo tài liệu hướng dẫn.

## 3. Trung thực khoa học (Scientific Integrity)

Tuyệt đối không được:

* Bịa accuracy, loss, precision, recall, F1-score.
* Bịa thời gian huấn luyện, dung lượng mô hình, kết quả confusion matrix.
* Bịa kết quả của ba seed (`SEEDS = [42, 123, 2026]`).
* Dùng số "minh họa" nhưng trình bày như kết quả thật.
* Viết phần Kết quả cuối kỳ trước khi có dữ liệu thực nghiệm thật từ Colab.
* Chọn mô hình tốt nhất trước khi có kết quả thật từ `04_model_comparison.ipynb`.
* Tuyên bố EfficientNetB0 tốt nhất chỉ vì đây là giải pháp đề xuất chính.
* Trích dẫn tài liệu không tồn tại (không bịa DOI/URL/tên tác giả).
* Dùng nguồn thứ cấp (blog, tóm tắt) thay cho bài báo gốc khi bài báo gốc
  có thể tìm được (ví dụ: dùng trực tiếp Sandler et al. 2018 cho MobileNetV2,
  Tan & Le 2019 cho EfficientNet).

Mọi số liệu trong báo cáo cuối kỳ phải truy vết được về một file CSV, JSON,
log hoặc hình cụ thể được sinh ra từ Colab (xem [[RESULT_REGISTRY]] khi
được tạo ở Giai đoạn 5).

Nếu chưa có kết quả Colab thật, phải ghi rõ trong mọi vị trí liên quan:

```text
CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ.
```

## 4. Quy tắc so sánh công bằng giữa ba mô hình

Ba mô hình (Custom CNN, MobileNetV2, EfficientNetB0) phải dùng chung:

* Cùng `train_manifest.csv` / `val_manifest.csv` / `test_manifest.csv`
  được tạo duy nhất một lần trong `00_dataset_eda.ipynb`.
* Cùng cách mã hóa nhãn (`class_mapping.json`).
* Cùng input resolution nếu hợp lý về mặt kỹ thuật.
* Cùng chiến lược preprocessing cơ bản (trừ preprocessing bắt buộc riêng
  của từng backbone pretrained, ví dụ chuẩn hóa theo ImageNet mean/std).
* Cùng augmentation policy cho tập train.
* Cùng batch size nếu bộ nhớ Colab cho phép.
* Cùng 3 seed: `[42, 123, 2026]`.
* Cùng nguyên tắc early stopping (theo validation loss).
* Cùng tiêu chí chọn checkpoint (theo validation, không theo test).
* Cùng tập test, dùng đúng một lần cho đánh giá cuối cùng.
* Cùng bộ metrics (xem Mục 5).

Test set **không được dùng** để chọn hyperparameter, số epoch, learning
rate, số layer fine-tuning, augmentation, hoặc để chọn mô hình tốt nhất
trong quá trình phát triển. Test set chỉ dùng cho đánh giá cuối cùng sau
khi thiết kế đã được cố định bằng validation set.

Nếu một kiến trúc yêu cầu cấu hình riêng (ví dụ MobileNetV2/EfficientNetB0
cần preprocessing riêng theo backbone, hoặc tỉ lệ fine-tuning learning rate
khác Custom CNN), lý do phải được ghi rõ trong [[DECISION_LOG]].

## 5. Bộ metrics bắt buộc

Accuracy; Precision/Recall/F1 macro; Precision/Recall/F1 weighted; per-class
Precision/Recall/F1; Confusion Matrix; training/validation loss & accuracy
curves; số tham số mô hình; dung lượng file model; thời gian huấn luyện;
độ trễ inference. Có thể bổ sung ROC-AUC multiclass one-vs-rest nếu triển
khai đúng và giải thích rõ. Macro F1 được xem là chỉ số quan trọng khi có
mất cân bằng lớp.

## 6. Ghi chú minh bạch về môi trường "local" của Claude

Claude (trợ lý AI hỗ trợ dự án này) không có quyền truy cập terminal thật
của máy người dùng. Các hành động "local" mà Claude thực hiện (tạo file,
kiểm tra cú pháp Python, kiểm tra JSON) chạy trong một sandbox Linux cách
ly, có Python 3.10 hệ thống nhưng **không có** môi trường conda `ML` của
người dùng và không có TensorFlow/Keras đã cài. Do đó:

* Claude không thể tự "chạy `conda activate ML`" theo nghĩa đúng của lệnh
  này trên máy người dùng.
* Mọi kiểm tra cú pháp/JSON mà Claude thực hiện chỉ là kiểm tra tĩnh, không
  thay thế cho việc người dùng tự kiểm tra trong môi trường `ML` thật của
  mình trước khi đẩy notebook lên Colab.
* Người dùng được khuyến nghị tự chạy `conda activate ML && python --version
  && which python` trên máy của mình để xác nhận môi trường trước khi mở
  notebook bằng Jupyter local (chỉ để xem/soạn, không để huấn luyện).

Xem thêm `environment_local_notes.md` ở thư mục gốc dự án.
