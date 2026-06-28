# Slide + Kịch bản báo cáo — Giải pháp `01_custom_cnn`

> **Đề tài:** Nhận diện bệnh lá cà chua bằng học sâu  
> **Giải pháp:** Custom CNN (`notebooks/01_custom_cnn_v1_3.ipynb`)  
> **Phạm vi báo cáo:** EDA · Kiến trúc · Pipeline · Kỳ vọng (chưa huấn luyện)  
> **Thời lượng gợi ý:** 10–12 phút  
> **Cập nhật:** 2026-06-27

---

## Lưu ý trước khi trình bày

- **Chưa huấn luyện** → **không** trình bày accuracy, F1, confusion matrix hay smoke test.
- Báo cáo tập trung: **EDA đã làm xong** + **thiết kế model/pipeline** + **kế hoạch train sau**.
- Số liệu EDA là số liệu thật từ canonical run `v3_1_1_20260626T064606Z`.

---

# PHẦN A — NỘI DUNG SLIDE (17 slide)

| # | Slide | Nội dung |
|---|---|---|
| 1 | Tiêu đề | Tên đề tài, nhóm, GVHD |
| 2 | Mục lục | 4 phần chính |
| 3 | Bài toán | Phân loại 10 lớp |
| 4 | Vì sao Custom CNN | Baseline from-scratch · bảng so sánh tham số |
| 5 | EDA là gì? | Mục tiêu khám phá dữ liệu |
| 6 | Quy trình EDA 7 bước | Cách xử lý chi tiết |
| 7 | Tổng quan dataset | 10 853 ảnh |
| 8 | Source group & leakage | Giải thích bằng ví dụ |
| 9 | Phân bố lớp | Bảng train |
| 10 | Chất lượng dữ liệu | Duplicate, source groups |
| 11 | Cách chia split | Train/val/test + PASS |
| 12 | Kiến trúc Custom CNN | 4 Conv blocks |
| 13 | Pipeline (1) | Chuẩn bị data + augment + train |
| 14 | Pipeline (2) | Đánh giá + cấu hình dự kiến |
| 15 | Huấn luyện: thực hiện sau | Kế hoạch 3 seed |
| 16 | Kỳ vọng & rủi ro | Đã kiểm soát gì |
| 17 | Kết luận | Cảm ơn |

---

## Bằng chứng: bảng so sánh tham số (Slide 4)

Các số **~460K / ~2.5M / ~5.3M** trong bản nháp cũ là **làm tròn hoặc ước lượng** — không có artifact tương ứng. Số **chính thức** dùng trong slide/kịch bản:

| Model | `total_params` | Run ID (seed 2026, smoke v1.3) | File nguồn |
|---|---:|---|---|
| Custom CNN | **459 722** | `custom_cnn_smoke_seed2026_20260627T012711Z` | `colab_artifacts/custom_cnn/custom_cnn_smoke_seed2026_20260627T012711Z/parameter_count.json` |
| MobileNetV2 | **2 270 794** | `mobilenetv2_smoke_seed2026_20260627T013440Z` | `colab_artifacts/mobilenetv2/mobilenetv2_smoke_seed2026_20260627T013440Z/parameter_count.json` |
| EfficientNetB0 | **4 062 381** | `efficientnetb0_smoke_seed2026_20260627T014850Z` | `colab_artifacts/efficientnetb0/efficientnetb0_smoke_seed2026_20260627T014850Z/parameter_count.json` |

**Cách đo:** Keras `Model.count_params()` sau khi build theo `src/model_builders.py`; ghi qua `extract_parameter_counts()` → `assemble_parameter_count_report()` → `parameter_count.json`.

**Nhất quán:** cùng kiến trúc → cùng `total_params` trên cả 3 seed (42, 123, 2026) trong Phase 3B v1.3.

**Trainable theo stage** *(transfer models — cùng file JSON)*:

| Model | Stage 1 trainable | Fine-tune trainable |
|---|---:|---:|
| Custom CNN | 458 250 | — |
| MobileNetV2 | 12 810 | 1 867 914 |
| EfficientNetB0 | 12 810 | 3 978 342 |

**Vì sao có ~5.3M trong protocol?** `TRAINING_PROTOCOL_v1.md` §11 ghi *"EfficientNetB0 nhỏ, ~5.3M params"* — đây là **ước lượng mô tả backbone**, không phải số đo model đầy đủ (backbone + head, 224×224, 10 lớp) trong dự án. Số đo thực tế: **4 062 381**.

**Trên slide:** dùng **459 722 / 2,27M / 4,06M** + footnote *"đo runtime, smoke v1.3"*.

---

> Ký hiệu: **[CHUYỂN SLIDE]** · **[NHẤN MẠNH]** · *(giải thích thuật ngữ)*

---

## Mở đầu (0:00 – 0:40) — Slide 1

Kính chào Thầy Lê Thanh Tùng và các bạn. Nhóm em là Nhóm 2, gồm ba thành viên: Đỗ Minh Khánh Ngân, Trần Gia Huy, và Nguyễn Tấn Phát.

Hôm nay em xin trình bày đề xuất giải pháp **Custom CNN** cho đề tài nhận diện bệnh lá cà chua. Vì nhóm em **chưa huấn luyện** mô hình, báo cáo hôm nay tập trung vào ba phần: **khám phá và xử lý dữ liệu (EDA)**, **kiến trúc mô hình**, và **pipeline huấn luyện dự kiến**. Phần huấn luyện và kết quả em sẽ thực hiện ở giai đoạn tiếp theo.

**[CHUYỂN SLIDE]** → Slide 2 (Mục lục), rồi Slide 3

---

## Bài toán (0:40 – 1:10) — Slide 3

Bài toán em giải quyết là **phân loại ảnh đa lớp** — *(nghĩa là đưa vào một ảnh, mô hình phải chọn đúng một nhãn trong nhiều nhãn)*.

Cụ thể: đầu vào là **một ảnh chụp lá cà chua**, đầu ra là **một trong mười nhãn** — chín loại bệnh và một lớp lá khỏe mạnh.

Mục tiêu giai đoạn này là xây dựng **pipeline khoa học, có kiểm soát**: dữ liệu được xử lý đúng cách trước khi train, kiến trúc và hyperparameter được ghi rõ trước khi chạy thực nghiệm.

**[CHUYỂN SLIDE]** → Slide 4

---

## Vì sao Custom CNN (1:10 – 1:50) — Slide 4

Trong dự án, em dự định so sánh ba kiến trúc. Hôm nay em trình bày **Custom CNN** — mô hình CNN huấn luyện **từ đầu**, không dùng trọng số ImageNet.

*(ImageNet là bộ dữ liệu ảnh lớn trên thế giới; nhiều mô hình được "học trước" trên ImageNet rồi tinh chỉnh cho bài toán mới — gọi là transfer learning.)*

Custom CNN có **459 722 tham số tổng** — em đo trực tiếp khi build model bằng Keras, ghi trong `parameter_count.json` của smoke run `custom_cnn_smoke_seed2026_20260627T012711Z`, kiến trúc định nghĩa tại `src/model_builders.py`.

So sánh quy mô trong cùng protocol: MobileNetV2 **2 270 794** tham số, EfficientNetB0 **4 062 381** tham số — cũng đo cùng cách, file tương ứng trong `colab_artifacts/mobilenetv2/` và `colab_artifacts/efficientnetb0/`. *(Nếu bị hỏi: ~460K là làm tròn của 459 722; ~2.5M và ~5.3M trong bản nháp cũ không chính xác — ~5.3M chỉ là ước lượng mô tả trong protocol, không phải số đo thực tế.)*

Em chọn Custom CNN làm giải pháp trình bày vì: kiến trúc gọn, dễ giải thích; kết quả sau này sẽ phản ánh trực tiếp chất lượng dataset; và nó là **baseline** để so sánh công bằng với hai mô hình transfer learning.

**[CHUYỂN SLIDE]** → Slide 5

---

## EDA là gì? (1:50 – 2:30) — Slide 5

**[NHẤN MẠNH]** Phần quan trọng nhất hôm nay là **EDA** — khám phá dữ liệu.

*(EDA = Exploratory Data Analysis: bước kiểm tra, làm sạch và hiểu dataset **trước khi** đưa vào huấn luyện.)*

Tại sao cần EDA? Vì nếu chia dữ liệu sai — ví dụ ảnh train và test quá giống nhau — thì dù mô hình đạt 99% accuracy cũng **không đáng tin**. EDA giúp em:

1. Biết dataset có bao nhiêu ảnh, bao nhiêu lớp
2. Phát hiện ảnh hỏng, ảnh trùng lặp
3. Nhận ra ảnh cùng nguồn gốc (augment) để tránh rò rỉ
4. Chia train / validation / test một cách công bằng
5. Xuất **manifest** — danh sách ảnh cố định, không được thay đổi khi train

**[CHUYỂN SLIDE]** → Slide 6

---

## Quy trình EDA 7 bước (2:30 – 4:00) — Slide 6

Em xin trình bày **cách xử lý dữ liệu** theo từng bước, để Thầy và các bạn thấy rõ em đã làm gì:

**Bước 1 — Quét toàn bộ dataset.** Em tải bộ Kaggle `kaustubhb999/tomatoleaf`, đếm được **11 000 ảnh**, **10 lớp bệnh**, mỗi ảnh kích thước **256×256 pixel**.

**Bước 2 — Kiểm tra ảnh hỏng.** Em thử mở từng ảnh; kết quả: **0 ảnh corrupt** — tất cả đọc được bình thường.

**Bước 3 — Tìm ảnh trùng hệt (exact duplicate).** Em tính **SHA256** — mã “vân tay” nội dung file — cho từng ảnh. Hai ảnh có cùng SHA256 nghĩa là **giống hệt từng pixel**, dù tên file khác nhau. Em tìm được **135 nhóm** như vậy (ví dụ một nhóm có 2 hoặc 3 ảnh trùng). Ở bước này em **chưa xóa** ảnh — chỉ **đánh dấu** chúng thuộc cùng một nhóm trùng.

**Bước 4 — Nhóm theo nguồn gốc (source group).** Bước này xử lý trường hợp **khác** với bước 3. Nhiều ảnh **không** trùng byte (SHA256 khác nhau) nhưng là **biến thể augment** — xoay, lật, crop — từ **cùng một ảnh gốc**. Em đọc **tên file** để gom chúng vào cùng một **source group** (ví dụ các file có cùng đoạn tên gốc + hậu tố UUID). Tổng cộng **9 828 source groups**. Bước 4 **không loại ảnh** — chỉ chuẩn bị đơn vị để **bước 6 chia split** sao cho cả nhóm luôn nằm cùng một tập train, val hoặc test.

**Bước 5 — Loại ảnh không đại diện (147 ảnh).** Đây là bước **áp dụng quyết định từ bước 3**, không phải xóa file trên ổ đĩa.

*(Em nói rõ hơn ở đoạn dưới — đây là phần Thầy hay hỏi.)*

Trong mỗi nhóm **exact duplicate** (bước 3), em chỉ **giữ đúng 1 ảnh đại diện** để đưa vào train/val/test. Các bản sao còn lại được gán cờ `selected_for_split = False` — lý do: `exact_duplicate_non_representative` — tức **trùng hệt nhưng không được chọn làm đại diện**.

**Cách chọn ảnh đại diện** (theo `src/data_utils.py`, hàm `select_exact_duplicate_representatives`):
1. Ưu tiên file **không** có tiền tố augment trong tên (ví dụ không bắt đầu bằng `Tomato___..._original_...`).
2. Nếu vẫn hòa, chọn đường dẫn **nhỏ nhất theo thứ tự alphabet** — để mọi lần chạy đều chọn cùng một ảnh.

**Ví dụ cụ thể:** Một nhóm có 3 ảnh Mosaic virus trùng SHA256 → giữ 1, loại 2. Một nhóm có 2 ảnh healthy trùng hệt → giữ 1, loại 1. Cộng dồn toàn dataset: **147 ảnh** bị loại khỏi split.

**Phép tính:** 11 000 − 147 = **10 853 ảnh** còn lại (`selected_for_split = True`) — đây mới là tập dùng để chia train / val / test và huấn luyện.

**Điều quan trọng cần nhấn mạnh:**
- **Không xóa** 147 ảnh khỏi dataset gốc — chúng vẫn nằm trong inventory để audit, chỉ **không** đưa vào manifest huấn luyện.
- **Không** loại ảnh augment **chỉ vì** cùng source group — các biến thể augment **khác byte** vẫn được giữ nếu không trùng SHA256; source group chỉ dùng để **chia split**, không dùng để bỏ ảnh (trừ khi trùng hệt và không phải đại diện).
- Dataset này **0** nhóm xung đột nhãn (cùng SHA256 nhưng gán hai lớp khác nhau) — nếu có, nhóm đó cũng sẽ bị loại toàn bộ khỏi split.

**Nguồn số liệu:** `split_summary.json` → `num_images_excluded_due_to_non_representative_duplicate_or_conflict: 147`; `CANONICAL_EDA_RUN.md` §5.

**Bước 6 — Chia train / val / test.** Em chỉ lấy **10 853 ảnh** đã được chọn ở bước 5. Chia theo **source group** — cả nhóm phải nằm trong **một** split duy nhất. Tỉ lệ **70% train, 15% val, 15% test**, seed cố định 42 để tái lập được.

**Bước 7 — Kiểm tra lại.** Em chạy script validation: **không có source group nào** xuất hiện ở cả train lẫn test. Kết quả: **PASS**.

**[CHUYỂN SLIDE]** → Slide 7

---

## Tổng quan dataset (4:00 – 4:30) — Slide 7

Tóm tắt sau EDA: ban đầu 11 000 ảnh, loại 147 ảnh duplicate không cần thiết, còn **10 853 ảnh** chia thành train **7 596**, val **1 628**, test **1 629**.

Mười lớp gồm: đốm vi khuẩn, bệnh sương mai sớm/muộn, nấm lá, đốm Septoria, nhện đỏ, đốm mục tiêu, virus cong vàng lá, virus khảm, và lá khỏe.

**Vì sao resize 224×224 khi train?** *(Ảnh gốc trên Kaggle là 256×256 — EDA ghi nhận đúng kích thước đó. Khi huấn luyện, pipeline resize về 224×224.)*

Em xin giải thích bốn lý do — dùng ngôn ngữ đơn giản:

1. **So sánh công bằng ba mô hình.** Dự án so sánh Custom CNN, MobileNetV2 và EfficientNetB0. `EXPERIMENT_RULES.md` yêu cầu cùng **input resolution**. Nếu mỗi model một kích thước thì khó biết model nào tốt hơn — có thể chỉ do ảnh to/nhỏ khác nhau.

2. **Transfer learning cần kích thước quen thuộc.** MobileNetV2 và EfficientNetB0 load trọng số **pretrained ImageNet** — các backbone này trong Keras được huấn luyện/hoạt động với input **224×224** là mặc định. Dùng đúng kích thước đó giúp tận dụng trọng số đã học sẵn.

3. **Tiết kiệm GPU trên Colab.** 224 nhỏ hơn 256 khoảng 12% mỗi chiều → ít pixel hơn → ít RAM/GPU hơn, giữ được `batch_size = 32`.

4. **Mất thông tin không đáng lo với bài toán này.** Bệnh lá nhận diện qua vết đốm, màu, texture — thu nhỏ nhẹ từ 256 xuống 224 thường vẫn giữ đủ dấu hiệu. Custom CNN train from scratch **có thể** dùng 256, nhưng em chọn 224 để **đồng bộ protocol** — ghi trong `TRAINING_PROTOCOL_v1.md` §4 và `src/data_pipeline.py` (hàm load ảnh gọi `tf.image.resize`).

**Cách nói nếu bị hỏi:** *"Dataset gốc 256×256; em resize 224×224 vì protocol cố định cho cả 3 model và phù hợp pretrained ImageNet — không phải vì dataset bắt buộc 224."*

**[CHUYỂN SLIDE]** → Slide 8

---

## Source group & leakage (4:30 – 5:20) — Slide 8

Em xin giải thích thêm khái niệm **source group** và **leakage** bằng ví dụ đơn giản:

Giả sử em có **một ảnh lá bệnh gốc**. Từ ảnh đó, người ta tạo thêm 3 ảnh: xoay 10 độ, lật ngang, zoom nhẹ. Bốn ảnh này **trông khác nhau** nếu so hash, nhưng thực chất **cùng một nguồn**.

Nếu em đặt 3 ảnh vào **train** và 1 ảnh vào **test**, mô hình lúc train đã học pattern của ảnh gốc rồi — lúc test gặp biến thể cùng gốc thì dễ đoán đúng. Điểm test sẽ **cao giả** — gọi là **data leakage** (rò rỉ dữ liệu).

Phiên bản EDA trước của nhóm em từng mắc lỗi này. Phiên bản hiện tại khắc phục bằng cách **không bao giờ tách** các ảnh cùng source group ra nhiều split.

**[CHUYỂN SLIDE]** → Slide 9

---

## Phân bố lớp (5:20 – 5:50) — Slide 9

Trước khi chia split, mười lớp **cân bằng hoàn hảo** — mỗi lớp 1 100 ảnh.

Sau khi loại duplicate và chia split, tập train hơi lệch: lớp Mosaic virus còn **692 ảnh**, các lớp khác từ 761 đến 770. Tỉ lệ chênh lệch khoảng **1.11 lần** — mất cân bằng nhẹ, chấp nhận được.

Theo protocol, em **không dùng class weighting** — *(tức không ép mô hình chú ý hơn vào lớp ít ảnh)* — vì mất cân bằng chưa đủ lớn.

**[CHUYỂN SLIDE]** → Slide 10

---

## Chất lượng dữ liệu (5:50 – 6:20) — Slide 10

Bảng trên slide tóm tắt các kiểm tra chất lượng: không ảnh hỏng, 135 nhóm trùng hệt, không xung đột nhãn, 9 828 source groups với 661 nhóm có nhiều hơn một ảnh.

Em cũng ghi nhận 71 cặp **near-duplicate** — ảnh gần giống nhau — nhưng chỉ dùng để **tham khảo**, **không** dùng để quyết định chia split.

**[CHUYỂN SLIDE]** → Slide 11

---

## Cách chia dữ liệu (6:20 – 7:00) — Slide 11

Kết quả chia split:

- **Train:** 7 596 ảnh (70%)
- **Val:** 1 628 ảnh (15%) — dùng để điều chỉnh mô hình trong lúc train
- **Test:** 1 629 ảnh (15%) — chỉ dùng **một lần** sau khi train xong

Validation báo **PASS**: **0 source group** xuyên giữa các split.

**[NHẤN MẠNH]** Ba file manifest (train, val, test) đã được **đóng băng**. Notebook huấn luyện chỉ được **đọc**, không được chia lại hay thay đổi.

**[CHUYỂN SLIDE]** → Slide 12

---

## Kiến trúc Custom CNN (7:00 – 7:50) — Slide 12

Custom CNN là mạng nơ-ron tích chập huấn luyện từ đầu, gồm:

1. **Rescaling** — chia pixel cho 255, đưa giá trị về khoảng 0–1
2. **Bốn khối convolution** — lần lượt 32, 64, 128, 256 bộ lọc; mỗi khối có Batch Normalization, ReLU, và Max Pooling *(giảm kích thước ảnh, giữ đặc trưng quan trọng)*
3. **Global Average Pooling** — gom đặc trưng thành vector
4. **Dense 256 + Dropout 0.4** — Dropout giúp giảm overfitting *(học vẹt train set)*
5. **Softmax 10 lớp** — xuất xác suất cho mỗi nhãn bệnh

Tổng **459 722 tham số**, không dùng pretrained weights.

**[CHUYỂN SLIDE]** → Slide 13

---

## Pipeline huấn luyện — phần 1 (7:50 – 8:40) — Slide 13

Pipeline em thiết kế trong notebook `01_custom_cnn_v1_3.ipynb`:

**Chuẩn bị dữ liệu:** đọc manifest đóng băng, verify SHA256, load ảnh từ đường dẫn trong manifest, **resize 224×224** *(ảnh gốc 256×256 — xem giải thích ở slide Tổng quan dataset)*.

**Augmentation — chỉ trên tập train:** lật ngang, xoay ±10°, dịch chuyển ±5%, zoom ±10%, chỉnh contrast ±10%. Val và test **không** augment — để đánh giá công bằng.

**Huấn luyện:** optimizer Adam, learning rate 0.001, batch size 32, tối đa 80 epoch. Dùng **early stopping** — nếu val loss không cải thiện sau 10 epoch thì dừng sớm. Chọn checkpoint có **val loss thấp nhất**.

**[CHUYỂN SLIDE]** → Slide 14

---

## Pipeline huấn luyện — phần 2 (8:40 – 9:20) — Slide 14

**Đánh giá sau train:**

- Chạy predict trên test set **một lần duy nhất** — không được nhìn test rồi quay lại sửa mô hình
- **Image-level:** accuracy, F1 trên 1 629 ảnh
- **Source-group-level:** gom dự đoán theo 1 481 source groups — theo yêu cầu audit EDA

**Cấu hình dự kiến:** 3 seed (42, 123, 2026) để đo độ ổn định; không class weighting; mọi tham số ghi trong `TRAINING_PROTOCOL_v1.md` **trước** khi train.

**[NHẤN MẠNH]** Pipeline này là **kế hoạch đã thiết kế**. Nhóm em **chưa chạy huấn luyện**.

**[CHUYỂN SLIDE]** → Slide 15

---

## Huấn luyện: thực hiện sau (9:20 – 9:50) — Slide 15

Bước tiếp theo của nhóm em:

1. Chạy notebook trên **Google Colab GPU**
2. Huấn luyện full mode với **3 seed**
3. Đánh giá test và so sánh với MobileNetV2, EfficientNetB0
4. Đăng ký kết quả vào registry của dự án

Phần này sẽ là nội dung **báo cáo tiếp theo** sau khi có kết quả thực nghiệm.

**[CHUYỂN SLIDE]** → Slide 16

---

## Kỳ vọng & rủi ro (9:50 – 10:20) — Slide 16

**Kỳ vọng:** Custom CNN có thể học được pattern bệnh trên 10 lớp. Transfer learning có thể mạnh hơn — cần chạy thực nghiệm mới biết.

**Rủi ro đã kiểm soát trước khi train:**
- Leakage → split theo source group ✅
- Overfitting → augmentation + dropout + early stopping
- Biến thể correlated → đánh giá thêm source-group-level

**[CHUYỂN SLIDE]** → Slide 17

---

## Kết luận (10:20 – 10:40) — Slide 17

Tóm lại:

1. **EDA hoàn tất** — 10 853 ảnh, split công bằng, không leakage
2. **Custom CNN** — kiến trúc baseline **459 722 tham số** (đo runtime), thiết kế xong
3. **Pipeline** — protocol ghi rõ, sẵn sàng huấn luyện
4. **Huấn luyện và kết quả** — thực hiện ở giai đoạn tiếp theo

Em cảm ơn Thầy và các bạn. Em sẵn sàng nhận câu hỏi.

---

# PHẦN C — CÂU HỎI DỰ KIẾN (Q&A)

**1. Source group là gì?**  
→ Nhóm ảnh cùng nguồn gốc (cùng file gốc hoặc biến thể augment). Không được tách ra nhiều split.

**2. Tại sao chưa train mà báo cáo?**  
→ GVHD cần xem EDA và thiết kế pipeline trước. Train cần GPU Colab, sẽ làm sau.

**3. Manifest đóng băng nghĩa là gì?**  
→ File CSV liệt kê ảnh train/val/test đã cố định. Không được chia lại để tránh thay đổi ngầm kết quả.

**4. Val và test khác nhau thế nào?**  
→ Val dùng trong lúc train (chọn checkpoint). Test chỉ dùng **một lần** cuối cùng để báo cáo.

**5. Tại sao 3 seed?**  
→ Chạy nhiều lần với random khác nhau để kết quả đáng tin, không phụ thuộc một lần may mắn.

**6. Số tham số ~460K / ~2.5M / ~5.3M lấy từ đâu?**  
→ **459 722 / 2 270 794 / 4 062 381** — đo runtime Keras (`total_params`), ghi trong `parameter_count.json` của smoke run v1.3 (2026-06-27). ~460K là làm tròn; ~2.5M và ~5.3M trong bản nháp **không có artifact** — ~5.3M chỉ là ước lượng mô tả trong `TRAINING_PROTOCOL_v1.md`, khác số đo model đầy đủ (**4 062 381**).

**7. Tại sao resize 224×224 trong khi ảnh gốc 256×256?**  
→ Quyết định **protocol**, không phải yêu cầu dataset. Ba lý do chính: (1) cùng kích thước cho 3 model; (2) MobileNetV2/EfficientNetB0 pretrained ImageNet dùng 224×224; (3) tiết kiệm GPU Colab. Ảnh gốc vẫn 256×256 trong EDA; resize khi load trong `src/data_pipeline.py`.

**8. 147 ảnh bị loại nghĩa là gì? Có xóa file không?**  
→ **Không xóa file.** Trong 135 nhóm **exact duplicate** (cùng SHA256), mỗi nhóm giữ **1 ảnh đại diện**, 147 bản sao còn lại gán `selected_for_split = False` (`exact_duplicate_non_representative`). 11 000 − 147 = **10 853** ảnh dùng để chia split. Ảnh augment **khác byte** (source group) **không** bị loại ở bước này — chỉ bị loại nếu trùng hệt và không được chọn làm đại diện. Nguồn: `split_summary.json`, `exact_duplicate_selection_report.csv`.
