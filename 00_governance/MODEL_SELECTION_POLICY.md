# MODEL_SELECTION_POLICY.md — Quy tắc chọn mô hình tốt nhất

**Viết TRƯỚC khi có bất kỳ kết quả thực nghiệm thật nào** (Giai đoạn 3A,
2026-06-21), nhằm tránh tình huống chọn mô hình rồi mới "hợp lý hoá" tiêu
chí lựa chọn sau khi đã thấy số liệu. Quy tắc này chỉ được sửa nếu lý do
thay đổi được ghi vào [[DECISION_LOG]] — không được sửa lặng lẽ sau khi đã
thấy kết quả của bất kỳ mô hình nào.

Xem thêm quy tắc so sánh công bằng và bộ metrics bắt buộc tại
[[EXPERIMENT_RULES]] (Mục 4–5).

## 1. Chỉ số chính (primary metric)

**Mean test Macro F1 trên 3 seed** (`SEEDS = [42, 123, 2026]`, xem
`src/config.py`) là chỉ số quyết định chính để so sánh Custom CNN,
MobileNetV2, EfficientNetB0.

Lý do dùng Macro F1 thay vì Accuracy làm chỉ số chính: Macro F1 tính trung
bình không trọng số qua các lớp, không bị chi phối bởi lớp đa số khi dataset
mất cân bằng — phù hợp với khả năng tomatoleaf có phân bố lớp không đều
(sẽ được xác nhận bằng số liệu thật ở `00_dataset_eda.ipynb`, không giả định
trước).

Mọi báo cáo Macro F1 trung bình **phải đi kèm độ lệch chuẩn (standard
deviation)** trên 3 seed, không báo cáo một số duy nhất.

## 2. Cấm dùng test set để thay đổi thiết kế

Test set **không được dùng** trong quá trình phát triển để: chọn kiến trúc;
chọn hyperparameter; chọn augmentation; chọn số epoch; chọn checkpoint. Toàn
bộ các lựa chọn này chỉ dựa trên train/validation. Test set chỉ được đánh
giá **một lần duy nhất cho mỗi seed**, sau khi quá trình huấn luyện và
checkpoint của seed đó đã được cố định dựa trên train/validation (xem
[[ARTIFACT_SCHEMA]], trạng thái `completed`).

Vi phạm quy tắc này (ví dụ chạy test set nhiều lần để "thử" rồi chọn lần kết
quả đẹp nhất) làm vô hiệu hoá toàn bộ tính hợp lệ của kết quả so sánh —
notebook `04_model_comparison.ipynb` (Giai đoạn 3B) phải có cơ chế chỉ tính
test set đúng một lần mỗi seed mỗi mô hình.

## 3. Khi kết quả "gần như tương đương"

### 3.1. Định nghĩa "gần như tương đương" (pre-registered, định nghĩa trước)

Hai mô hình được coi là *gần như tương đương về Macro F1* khi:

```
| mean_test_macro_f1(model_A) - mean_test_macro_f1(model_B) | < 0.005
```

Ngưỡng `0.005` là **ngưỡng quyết định kỹ thuật (engineering decision
threshold)** do nhóm tự đặt trước khi có kết quả, **không phải ngưỡng ý
nghĩa thống kê (statistical significance threshold)**. Với chỉ 3 seed mỗi
mô hình, cỡ mẫu quá nhỏ để chạy kiểm định thống kê có độ tin cậy (ví dụ
t-test) một cách có ý nghĩa — báo cáo cuối kỳ **không được** tuyên bố "khác
biệt có ý nghĩa thống kê" hoặc "không có ý nghĩa thống kê" giữa các mô hình
chỉ dựa trên 3 seed. Có thể trình bày khoảng giá trị (mean ± std) và để
người đọc tự đánh giá, kèm câu lưu ý rõ về cỡ mẫu nhỏ.

### 3.2. Thứ tự tiêu chí phụ khi "gần như tương đương"

Nếu hai (hoặc cả ba) mô hình rơi vào ngưỡng gần-tương-đương ở trên, xét theo
đúng thứ tự sau (không đảo thứ tự, không chọn tiêu chí có lợi cho
EfficientNetB0 sau khi đã biết kết quả):

1. **Độ ổn định qua seed** — độ lệch chuẩn Macro F1 nhỏ hơn giữa 3 seed
   (mô hình ổn định hơn được ưu tiên).
2. **Số lượng tham số (parameter count)** — mô hình ít tham số hơn được ưu
   tiên (tiêu chí hiệu quả, không phải tiêu chí "đúng/sai").
3. **Dung lượng file model** (`.h5`/`.keras`/SavedModel) — file nhỏ hơn
   được ưu tiên.
4. **Độ trễ inference (inference latency)**, đo trong **cùng điều kiện**
   (cùng phần cứng Colab session, cùng batch size, cùng số lần lặp lấy
   trung bình) — độ trễ thấp hơn được ưu tiên.
5. **Mục tiêu triển khai (deployment goal)** của dự án (ví dụ ưu tiên mô
   hình nhẹ nếu hướng tới thiết bị di động/IoT) — tiêu chí định tính cuối
   cùng, chỉ dùng khi 4 tiêu chí trên vẫn không phân định được.

## 4. Không đổi quy tắc sau khi thấy kết quả

Quy tắc ở Mục 1–3 **không được thay đổi** sau khi đã có kết quả thật của bất
kỳ mô hình nào, trừ khi: (a) phát hiện lỗi logic/kỹ thuật rõ ràng trong quy
tắc; và (b) lý do thay đổi được ghi đầy đủ vào [[DECISION_LOG]] kèm ngày, mô
tả lỗi, và xác nhận rằng thay đổi không nhằm mục đích làm cho một mô hình cụ
thể (đặc biệt EfficientNetB0, giải pháp đề xuất chính) trông tốt hơn.

## 5. Liên kết với các file khác

* Bộ metrics đầy đủ bắt buộc báo cáo: [[EXPERIMENT_RULES]] Mục 5.
* Trạng thái run/seed và quy tắc resume: [[ARTIFACT_SCHEMA]].
* Mọi số liệu dùng trong quyết định cuối cùng phải truy vết được tới file
  artifact cụ thể: [[RESULT_REGISTRY]] (sẽ điền ở Giai đoạn 5).
