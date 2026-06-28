# Script thuyết trình — Đề xuất giải pháp nhận diện bệnh lá cà chua (v2)

> **Phiên bản v2 (Giai đoạn 2.1 — hiệu đính)**, dùng kèm
> `proposed_solution_slides_v2.pdf`. KHÔNG ghi đè `presentation_script.md`
> gốc. Thay đổi so với v1:
> - Phần 1: câu mở đầu được làm mềm + có nguồn thật (Matić, 2021), theo
>   Fix 3 của Giai đoạn 2.1.
> - Phần 4a: sửa "kiểm định (validation)" → "xác thực (validation)" (Fix 6
>   --- tránh nhầm "kiểm định" với kiểm định thống kê).
> - Phần 4b: sửa câu "tập test dùng đúng một lần" thành nguyên tắc chính
>   xác hơn (Fix 5).
> - Phần 5a: bỏ khẳng định chắc chắn "Custom CNN ít tham số nhất" (Fix 4).
> - Phần Kết thúc: ghi rõ slide phụ lục tài liệu tham khảo nằm sau
>   `\appendix`, không tính vào tổng số slide chính (Fix 2).
>
> Tổng thời lượng mục tiêu: **9 phút 30 giây – 10 phút** cho các slide
> CHÍNH (không gồm slide phụ lục). Mỗi đoạn ghi rõ slide tương ứng (theo
> file trong `slides_v2/`), thời gian gợi ý, và lời nói mẫu (có thể đọc
> gần như nguyên văn hoặc diễn đạt lại theo phong cách của người nói).
>
> Ký hiệu: **[NHẤN MẠNH]** = nói chậm/nhấn giọng; **[CHUYỂN SLIDE]** =
> điểm chuyển sang slide kế tiếp; *(giải thích)* = phần giải thích thuật
> ngữ cho người mới, có thể bỏ nếu khán giả đã quen thuộc.

---

## Mở đầu (0:00 – 0:30) — Slide tiêu đề

Kính chào Thầy Lê Thanh Tùng và các bạn. Nhóm em là Nhóm 2, gồm ba thành
viên: Đỗ Minh Khánh Ngân, Trần Gia Huy, và Nguyễn Tấn Phát. Hôm nay nhóm
em xin trình bày đề xuất giải pháp cho đề tài "Nhận diện bệnh lá cà chua
bằng học sâu", trong đó giải pháp được đề xuất chính là EfficientNetB0,
kết hợp với tăng cường dữ liệu, học chuyển giao và tinh chỉnh mô hình.

**[CHUYỂN SLIDE]** → Slide "Tại sao cần tự động nhận diện bệnh lá cà
chua?"

---

## Phần 1 (0:30 – 1:30) — Đặt vấn đề & Ý nghĩa thực tiễn

Bệnh hại trên lá có thể làm giảm năng suất và chất lượng cây cà chua —
theo một bài tổng quan năm 2021 của Matić về các bệnh phổ biến trên cây
cà chua ở khu vực Địa Trung Hải. Hiện nay, việc nhận diện bệnh lá chủ yếu
dựa vào quan sát thủ công của nông dân hoặc chuyên gia nông nghiệp. Cách
làm này có ba hạn chế: tốn thời gian, khó mở rộng quy mô, và dễ thiếu
nhất quán giữa các lần đánh giá khác nhau.

**[NHẤN MẠNH]** Câu hỏi nhóm em đặt ra là: liệu học sâu — *(giải thích:
học sâu, tiếng Anh là Deep Learning, là một nhánh của học máy dùng các
mạng nơ-ron nhiều lớp để tự học đặc trưng từ dữ liệu, ví dụ từ ảnh)* — có
thể hỗ trợ tầm soát ban đầu một cách nhanh và nhất quán hơn không?

Về ý nghĩa thực tiễn, nhóm em muốn nhấn mạnh: một mô hình tốt chỉ nên
đóng vai trò là **công cụ hỗ trợ tham khảo**, giúp người trồng có gợi ý
ban đầu trước khi hỏi ý kiến chuyên gia — **không** thay thế chẩn đoán
nông học chính thức.

**[CHUYỂN SLIDE]** → Slide "Bài toán: phân loại ảnh lá cà chua đa lớp"

---

## Phần 2a (1:30 – 2:20) — Phát biểu bài toán & Dataset

Bài toán nhóm em giải quyết là phân loại ảnh lá cà chua đa lớp —
*(giải thích: "đa lớp" nghĩa là mô hình phải chọn một nhãn trong nhiều
nhãn có thể, ví dụ chọn 1 trong 10 loại bệnh, khác với bài toán chỉ có
hai lựa chọn đúng/sai)*. Đầu vào là một ảnh lá cà chua đơn lẻ, đầu ra là
tên lớp bệnh hoặc lá khỏe mạnh.

**[NHẤN MẠNH]** Nhóm em xin nói rõ phạm vi: đề tài **không** bao gồm
Object Detection, YOLO, Image Segmentation, phát hiện nhiều lá trong một
ảnh, hay xây dựng ứng dụng web/mobile hoàn chỉnh. Những hướng này được
ghi nhận là hướng phát triển tương lai.

Về dataset, nhóm em dự kiến dùng bộ dữ liệu "Tomato Leaf Disease
Detection" công khai trên Kaggle. Tuy nhiên, nhóm em xin minh bạch: số
lớp và số ảnh chính xác **chưa được xác minh bằng số liệu thật** ở giai
đoạn đề xuất này — việc xác minh sẽ được thực hiện trực tiếp trên Google
Colab ở bước khám phá dữ liệu (EDA).

**[CHUYỂN SLIDE]** → Slide "Khó khăn của bài toán"

---

## Phần 2b (2:20 – 3:00) — Khó khăn của bài toán

Nhóm em dự kiến gặp bốn khó khăn chính. Một, một số bệnh lá có biểu hiện
trực quan khá giống nhau ở giai đoạn đầu, dễ gây nhầm lẫn cho mô hình.
Hai, dataset có thể mất cân bằng giữa các lớp — *(giải thích: mất cân
bằng lớp nghĩa là số ảnh của một số bệnh nhiều hơn hẳn các bệnh khác,
khiến mô hình dễ "thiên vị" lớp có nhiều ảnh)*. Ba, có nguy cơ rò rỉ dữ
liệu — *(giải thích: rò rỉ dữ liệu, hay data leakage, xảy ra khi các ảnh
gần giống nhau, ví dụ chụp liên tiếp cùng một lá, bị chia vào cả tập
huấn luyện và tập kiểm tra, làm kết quả đánh giá trông tốt hơn thực tế)*.
Bốn, ảnh trong dataset thường được chụp trong điều kiện kiểm soát, nên có
thể chưa đại diện đầy đủ cho ảnh ngoài đồng ruộng thực tế.

**[CHUYỂN SLIDE]** → Slide "Vì sao chọn EfficientNetB0..."

---

## Phần 3a (3:00 – 4:10) — Vì sao chọn EfficientNetB0

Nhóm em chọn EfficientNetB0 làm giải pháp đề xuất chính vì ba lý do.

Một, EfficientNetB0 dùng kỹ thuật gọi là *compound scaling* — *(giải
thích: thay vì chỉ tăng độ sâu mạng, hoặc chỉ tăng độ rộng, hoặc chỉ tăng
độ phân giải ảnh đầu vào một cách riêng lẻ, compound scaling tăng đồng
thời cả ba yếu tố này theo một tỉ lệ được tính toán cân bằng)*. Hai, theo
công bố gốc của Tan và Le năm 2019, EfficientNet đạt độ chính xác cạnh
tranh trên ImageNet với số tham số và chi phí tính toán thấp hơn nhiều
kiến trúc trước đó. Ba, EfficientNetB0 có sẵn dưới dạng đã huấn luyện
trước (pretrained) trong Keras Applications, cho phép áp dụng học chuyển
giao trực tiếp.

**[NHẤN MẠNH]** Nhóm em muốn nói rõ: EfficientNetB0 là giải pháp đề xuất
**chính**, nhưng điều này **không đồng nghĩa** với việc nó sẽ là mô hình
tốt nhất. Kết luận đó chỉ được đưa ra sau khi có kết quả thực nghiệm thật
so sánh với Custom CNN và MobileNetV2.

**[CHUYỂN SLIDE]** → Slide "Pipeline đề xuất"

---

## Phần 3b (4:10 – 5:20) — Pipeline đề xuất

Pipeline xử lý dự kiến gồm các bước: ảnh đầu vào, tiền xử lý, tăng cường
dữ liệu — *(giải thích: tăng cường dữ liệu, Data Augmentation, là kỹ
thuật tạo thêm biến thể của ảnh huấn luyện, ví dụ xoay nhẹ, lật ảnh, thay
đổi độ sáng, để mô hình học tổng quát hơn và giảm nguy cơ học vẹt/quá
khớp)* — chỉ áp dụng cho tập huấn luyện, sau đó đưa vào backbone
EfficientNetB0 đã được huấn luyện trước trên ImageNet.

Quy trình học chuyển giao gồm hai giai đoạn. Giai đoạn một là *feature
extraction* — *(giải thích: đóng băng, tức giữ nguyên, toàn bộ trọng số
của backbone, chỉ huấn luyện phần phân loại mới thêm vào phía trên)*.
Giai đoạn hai là *fine-tuning*, tức tinh chỉnh mô hình — *(giải thích: mở
một phần các lớp cuối của backbone để tiếp tục huấn luyện, nhưng với tốc
độ học rất nhỏ, để không phá vỡ những đặc trưng tốt đã học được từ
ImageNet)*.

**[NHẤN MẠNH]** Vì sao cần học chuyển giao? Vì dataset của nhóm em nhỏ
hơn ImageNet rất nhiều — huấn luyện một mạng sâu từ đầu với lượng dữ liệu
nhỏ dễ dẫn đến quá khớp (overfitting).

**[CHUYỂN SLIDE]** → Slide "Thiết kế thực nghiệm & chỉ số đánh giá"

---

## Phần 4a (5:20 – 6:20) — Thiết kế thực nghiệm & chỉ số đánh giá

Về thiết kế thực nghiệm, nhóm em chia dữ liệu theo tỉ lệ 70% huấn luyện,
15% xác thực (validation), 15% kiểm tra (test), theo cách chia phân
tầng để giữ đúng tỉ lệ các lớp. Mỗi mô hình sẽ được chạy lại với ba giá
trị seed cố định — *(giải thích: seed là số khởi tạo ngẫu nhiên; chạy lại
với nhiều seed giúp kiểm tra xem kết quả có ổn định hay chỉ là may rủi
một lần chạy)* — là 42, 123, và 2026.

Về chỉ số đánh giá, ngoài accuracy, nhóm em đặc biệt chú trọng Macro
F1-score — *(giải thích: Macro F1 tính điểm F1 cho từng lớp rồi lấy trung
bình đều, không bị "lệch" về phía lớp có nhiều ảnh, nên phản ánh đúng
hơn khi dữ liệu mất cân bằng)*, cùng với confusion matrix, số tham số,
dung lượng model, thời gian huấn luyện và độ trễ khi suy luận (inference).

**[CHUYỂN SLIDE]** → Slide "Kế hoạch so sánh công bằng 3 mô hình"

---

## Phần 4b (6:20 – 7:00) — Kế hoạch so sánh công bằng 3 mô hình

Để so sánh công bằng, ba mô hình Custom CNN, MobileNetV2, EfficientNetB0
sẽ dùng chung manifest dữ liệu, cùng chính sách tăng cường dữ liệu, cùng
batch size, cùng ba seed, và cùng tiêu chí chọn checkpoint dựa trên tập
xác thực (validation) — **không** dựa trên tập kiểm tra (test).

**[NHẤN MẠNH]** Nhóm em xin nói rõ nguyên tắc sử dụng tập kiểm tra: tập
kiểm tra **không** được dùng để điều chỉnh kiến trúc, siêu tham số,
augmentation, số epoch, hay chọn checkpoint. Với mỗi seed, tập kiểm tra
chỉ được đánh giá **sau khi** toàn bộ quy trình huấn luyện và checkpoint
đã được cố định dựa trên tập huấn luyện và tập xác thực — không phải chỉ
đơn giản là "dùng một lần".

Notebook tổng hợp so sánh sẽ chỉ đọc lại kết quả thật đã lưu từ ba
notebook huấn luyện — không huấn luyện lại, và sẽ báo lỗi rõ ràng nếu
thiếu dữ liệu, thay vì tự điền số liệu giả.

**[CHUYỂN SLIDE]** → Slide "Kết quả kỳ vọng"

---

## Phần 5a (7:00 – 7:55) — Kết quả kỳ vọng

**[NHẤN MẠNH]** Nhóm em xin nhấn mạnh rất rõ: đây là phần **kỳ vọng định
tính**, dựa trên đặc điểm kỹ thuật đã công bố của các kiến trúc, **hoàn
toàn không phải số liệu thực nghiệm thật**. Nhóm em chưa chạy thực nghiệm
nên chưa có con số nào để báo cáo.

Về định hướng, Custom CNN được nhóm em thiết kế theo hướng nhỏ gọn, đóng
vai trò baseline; số tham số thực tế sẽ được thống kê sau khi mô hình
được xây dựng — nhóm em **chưa** khẳng định nó sẽ có ít tham số nhất.
Nhóm em chỉ kỳ vọng độ chính xác của Custom CNN thấp hơn hai mô hình học
chuyển giao, vì không có tri thức trước từ ImageNet. MobileNetV2 được kỳ
vọng cạnh tranh nhất về thời gian inference và dung lượng model, nhờ kỹ
thuật depthwise separable convolution. EfficientNetB0 được kỳ vọng có độ
chính xác cạnh tranh nhờ compound scaling, nhưng chi phí tính toán so với
MobileNetV2 trên dataset này thì nhóm em chưa biết trước — chỉ có thực
nghiệm thật mới trả lời được.

**[CHUYỂN SLIDE]** → Slide "Rủi ro & hạn chế"

---

## Phần 5b (7:55 – 8:40) — Rủi ro & hạn chế

Nhóm em cũng nhận diện một số rủi ro: dataset có thể mất cân bằng lớp
hoặc chứa ảnh gần trùng; thời lượng GPU miễn phí trên Colab có hạn, ảnh
hưởng số epoch và số seed có thể chạy; phạm vi hiện tại chỉ xử lý ảnh lá
đơn trong điều kiện tương đối kiểm soát, chưa xử lý ảnh đồng ruộng phức
tạp; và ba seed giúp ước lượng độ ổn định nhưng chưa thay thế hoàn toàn
cho kiểm định thống kê chính thức.

**[CHUYỂN SLIDE]** → Slide "Kế hoạch thực hiện & kết luận"

---

## Phần 6 (8:40 – 9:25) — Kế hoạch thực hiện & Kết luận

Về kế hoạch thực hiện, nhóm em sẽ hoàn thiện sáu notebook Colab, chạy
notebook khám phá dữ liệu để xác minh dataset thật, huấn luyện ba mô hình
với ba seed mỗi mô hình trên Colab, đăng ký toàn bộ kết quả thật vào số
đăng ký kết quả, tổng hợp so sánh, và cuối cùng hoàn thiện báo cáo và
slide cuối kỳ dựa trên kết quả thật đó.

**[NHẤN MẠNH]** Tóm lại, nhóm em đề xuất xây dựng và so sánh công bằng ba
giải pháp CNN cho bài toán phân loại ảnh lá cà chua, trong đó
EfficientNetB0 là hướng đề xuất chính — nhưng kết luận mô hình nào tốt
nhất sẽ chờ đến khi có thực nghiệm thật.

**[CHUYỂN SLIDE]** → Slide "Cảm ơn"

---

## Kết thúc (9:25 – 9:50)

Nhóm em xin cảm ơn Thầy Lê Thanh Tùng và các bạn đã theo dõi. Nhóm em rất
mong nhận được góp ý và sẵn sàng trả lời câu hỏi.

*(Slide tài liệu tham khảo nằm SAU lệnh `\appendix` trong file
`proposed_solution_slides_v2.tex`, nên KHÔNG được tính vào tổng số slide
chính hiển thị ở footline — đây là slide phụ lục, không cần đọc trên lớp
trừ khi có câu hỏi yêu cầu trích dẫn cụ thể.)*

---

## Tổng thời gian dự kiến

| Phần | Thời gian | Cộng dồn |
|---|---|---|
| Mở đầu | 0:30 | 0:30 |
| 1. Đặt vấn đề & Ý nghĩa | 1:00 | 1:30 |
| 2a. Bài toán & Dataset | 0:50 | 2:20 |
| 2b. Khó khăn | 0:40 | 3:00 |
| 3a. Vì sao EfficientNetB0 | 1:10 | 4:10 |
| 3b. Pipeline đề xuất | 1:10 | 5:20 |
| 4a. Thiết kế thực nghiệm & chỉ số | 1:00 | 6:20 |
| 4b. So sánh công bằng | 0:40 | 7:00 |
| 5a. Kết quả kỳ vọng | 0:55 | 7:55 |
| 5b. Rủi ro & hạn chế | 0:45 | 8:40 |
| 6. Kế hoạch thực hiện & Kết luận | 0:45 | 9:25 |
| Kết thúc | 0:25 | **9:50** |

Tổng: khoảng **9 phút 50 giây** cho các slide chính, nằm trong khung
9:30–10:00 phút yêu cầu (slide phụ lục tài liệu tham khảo không tính vào
thời lượng thuyết trình bắt buộc).
