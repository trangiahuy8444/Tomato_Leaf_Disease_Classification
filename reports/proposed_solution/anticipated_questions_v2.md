# Câu hỏi dự kiến & câu trả lời (anticipated Q&A) — v2

> **Phiên bản v2 (Giai đoạn 2.1 — hiệu đính)**. KHÔNG ghi đè
> `anticipated_questions.md` gốc. Thay đổi so với v1:
> - Câu 6: chuẩn hoá thuật ngữ "tập huấn luyện/tập xác thực/tập kiểm tra"
>   (Fix 6) và bổ sung nguyên tắc chính xác về việc sử dụng tập kiểm tra
>   (Fix 5), thay cho cách diễn đạt "chia một lần duy nhất" dễ gây hiểu
>   nhầm.
> - Câu 7 và Câu 14: chuẩn hoá thuật ngữ tương tự (Fix 6); nội dung/lập
>   luận không đổi.
>
> Tài liệu này chuẩn bị cho phần hỏi-đáp sau buổi thuyết trình đề xuất.
> Mọi câu trả lời tuân thủ nguyên tắc không bịa số liệu thực nghiệm
> (xem `00_governance/EXPERIMENT_RULES.md`): khi câu hỏi đòi hỏi một con
> số cụ thể mà nhóm chưa có, câu trả lời sẽ nói rõ là chưa có và mô tả
> cách nhóm sẽ trả lời câu hỏi đó sau khi có kết quả thật.

---

### 1. Vì sao nhóm chọn EfficientNetB0 là giải pháp đề xuất chính, mà không chọn ResNet50 hoặc một kiến trúc khác?

EfficientNetB0 được thiết kế theo nguyên lý *compound scaling* — tăng
đồng thời và cân bằng độ sâu, độ rộng, và độ phân giải ảnh đầu vào, thay
vì chỉ tăng một chiều như nhiều kiến trúc trước đó. Theo công bố gốc của
Tan và Le (2019), điều này giúp EfficientNet đạt độ chính xác cạnh tranh
trên ImageNet với số tham số và chi phí tính toán (FLOPS) thấp hơn đáng
kể so với nhiều CNN trước đó, bao gồm các kiến trúc thuộc họ ResNet.
ResNet50 vẫn là một kiến trúc rất tốt và phổ biến, nhưng nhóm chọn
EfficientNetB0 vì nó cân bằng tốt giữa hiệu năng kỳ vọng và chi phí tính
toán phù hợp với tài nguyên Colab miễn phí mà nhóm sử dụng. Đây là lựa
chọn dựa trên đặc điểm kỹ thuật đã công bố, **không phải** kết luận dựa
trên thực nghiệm so sánh trực tiếp ResNet50 với EfficientNetB0 trên
dataset này — nhóm không thực nghiệm với ResNet50 trong phạm vi đề tài.

---

### 2. Vì sao vẫn cần xây dựng Custom CNN trong khi đã có hai mô hình Transfer Learning mạnh hơn?

Custom CNN đóng vai trò là **đường cơ sở (baseline)**. Nó cho biết hiệu
năng đạt được khi không sử dụng tri thức đã học từ ImageNet, từ đó nhóm
có thể đo lường cụ thể "lợi ích" mà học chuyển giao mang lại trên chính
dataset này, thay vì chỉ giả định lợi ích đó từ lý thuyết. Custom CNN
cũng giúp nhóm hiểu rõ tác động của từng thành phần kiến trúc cơ bản
(Conv2D, Batch Normalization, ReLU, MaxPooling, Dropout...) mà không bị
"che" bởi một backbone phức tạp đã huấn luyện trước.

---

### 3. Vì sao cần MobileNetV2 nếu mục tiêu chính là EfficientNetB0?

MobileNetV2 đại diện cho nhóm kiến trúc được thiết kế cho thiết bị hạn
chế tài nguyên (ví dụ điện thoại), nhờ kỹ thuật depthwise separable
convolution và các khối inverted residual với linear bottleneck
(Sandler và cộng sự, 2018). So sánh EfficientNetB0 với MobileNetV2 giúp
nhóm trả lời câu hỏi thực tiễn: nếu một ngày cần triển khai mô hình lên
thiết bị di động hoặc biên (edge device), đánh đổi giữa độ chính xác và
chi phí tính toán giữa hai lựa chọn này là gì — một câu hỏi mà chỉ so
sánh với Custom CNN không trả lời được.

---

### 4. Học chuyển giao (Transfer Learning) là gì và vì sao nhóm chọn hướng này?

Học chuyển giao là việc tái sử dụng tri thức đã học từ một mô hình được
huấn luyện trên một bài toán/dataset lớn (ở đây là ImageNet) cho một bài
toán mới có ít dữ liệu hơn (Pan và Yang, 2010). Nhóm chọn hướng này vì
dataset Tomato Leaf Disease có quy mô nhỏ hơn ImageNet rất nhiều; huấn
luyện một mạng sâu từ đầu với lượng dữ liệu nhỏ có nguy cơ quá khớp
(overfitting) cao hơn. Các đặc trưng cấp thấp (biên dạng, màu sắc,
texture) học được từ ImageNet có khả năng tái sử dụng tốt cho ảnh lá cây
(TensorFlow, 2024).

---

### 5. Fine-tuning khác feature extraction như thế nào, và vì sao cần cả hai bước?

Feature extraction là giữ nguyên (đóng băng) toàn bộ trọng số của
backbone, chỉ huấn luyện phần phân loại (classification head) mới thêm
vào. Fine-tuning là mở một phần các lớp cuối của backbone để tiếp tục
huấn luyện, nhưng với tốc độ học (learning rate) nhỏ hơn nhiều so với
giai đoạn feature extraction, theo khuyến nghị của hướng dẫn TensorFlow
về Transfer Learning. Nhóm thực hiện cả hai bước theo thứ tự đó vì: nếu
mở backbone ngay từ đầu khi classification head còn chưa ổn định,
gradient lớn có thể "phá vỡ" các đặc trưng tốt đã học từ ImageNet; huấn
luyện head trước giúp ổn định hệ thống trước khi tinh chỉnh backbone.

---

### 6. Nhóm sẽ tránh rò rỉ dữ liệu (data leakage) như thế nào?

Nhóm thực hiện chia tập huấn luyện (training set), tập xác thực
(validation set) và tập kiểm tra (test set) một lần duy nhất, ngay tại
notebook khám phá dữ liệu (`00_dataset_eda.ipynb`), và toàn bộ ba mô hình
sau đó đều dùng đúng manifest này — không tự chia lại dữ liệu riêng. Nhóm
cũng dự kiến kiểm tra ảnh gần trùng (near-duplicate detection) trong cùng
notebook, để đảm bảo các ảnh giống nhau (ví dụ chụp liên tiếp cùng một
lá) không bị chia vào cả tập huấn luyện và tập kiểm tra. Việc tăng cường
dữ liệu chỉ áp dụng cho tập huấn luyện, không áp dụng cho tập xác
thực/tập kiểm tra, để đánh giá phản ánh đúng dữ liệu thật.

Ngoài việc chia tách một lần, nhóm còn áp dụng một nguyên tắc chặt hơn
trong suốt quá trình huấn luyện: **tập kiểm tra (test set) không được
dùng để điều chỉnh kiến trúc, siêu tham số, augmentation, số epoch, hoặc
chọn checkpoint.** Với mỗi seed, tập kiểm tra chỉ được đánh giá sau khi
toàn bộ quy trình huấn luyện và checkpoint đã được cố định dựa trên tập
huấn luyện và tập xác thực — việc chia tách dữ liệu đúng cách chỉ là điều
kiện cần, chưa đủ để tránh rò rỉ thông tin nếu tập kiểm tra vẫn bị "nhìn
thấy" gián tiếp qua các lựa chọn trong quá trình huấn luyện.

---

### 7. Vì sao chọn tỉ lệ chia 70/15/15 mà không phải một tỉ lệ khác?

Tỉ lệ 70/15/15 là một lựa chọn phổ biến và hợp lý cho bài toán phân loại
ảnh cỡ trung bình: 70% cho tập huấn luyện (training set) đảm bảo đủ dữ
liệu để mô hình học, 15% cho tập xác thực (validation set) đủ để theo
dõi và chọn checkpoint/siêu tham số một cách đáng tin cậy, và 15% còn lại
dành riêng cho tập kiểm tra (test set) để đánh giá cuối cùng một cách
độc lập. Tỉ lệ chính xác này sẽ được áp dụng nhất quán cho cả ba mô hình;
nếu sau khi xem dữ liệu thật (ví dụ nếu một lớp có rất ít ảnh) cần điều
chỉnh, quyết định đó sẽ được ghi lại trong `00_governance/DECISION_LOG.md`
kèm lý do.

---

### 8. Vì sao chạy với 3 seed mà không phải 1 lần hoặc 10 lần?

Chạy với nhiều seed giúp đánh giá độ ổn định của kết quả — một mô hình có
thể đạt kết quả tốt "ngẫu nhiên" ở một lần chạy do cách khởi tạo trọng số
hoặc thứ tự dữ liệu. Ba seed là một con số thực tế, cân bằng giữa việc có
đủ dữ liệu để ước lượng mean và độ lệch chuẩn (std) của kết quả, và giới
hạn thời gian/tài nguyên GPU miễn phí trên Google Colab khi phải chạy ba
mô hình. Đây không phải là số lượng tối ưu về mặt thống kê (nhiều seed
hơn luôn cho ước lượng đáng tin cậy hơn), mà là một đánh đổi thực tế đã
được ghi nhận như một hạn chế của đề tài.

---

### 9. Vì sao không chỉ dùng accuracy để đánh giá mô hình?

Accuracy có thể gây hiểu nhầm khi dataset mất cân bằng lớp: một mô hình
có thể đạt accuracy cao chỉ bằng cách dự đoán đúng các lớp có nhiều ảnh
và sai gần hết các lớp có ít ảnh. Vì vậy nhóm bổ sung Macro F1-score
(trung bình đều F1 của từng lớp, không bị lệch về lớp nhiều ảnh), Weighted
F1-score, precision/recall theo từng lớp, và confusion matrix để có cái
nhìn đầy đủ hơn về việc mô hình có nhầm lẫn lớp nào với lớp nào.

---

### 10. Nếu dataset mất cân bằng lớp, nhóm xử lý như thế nào?

Mức độ mất cân bằng lớp thật sẽ được xác minh trong
`00_dataset_eda.ipynb`. Nếu phát hiện mất cân bằng đáng kể, nhóm dự kiến
xem xét các hướng xử lý như class weighting (tăng trọng số cho lớp ít
ảnh trong hàm loss) và/hoặc tăng cường dữ liệu có mục tiêu hơn cho lớp ít
ảnh. Quyết định cụ thể (có dùng class weighting hay không, và cách áp
dụng) sẽ được ghi lại trong `00_governance/DECISION_LOG.md` kèm lý do, và
áp dụng nhất quán cho cả ba mô hình để đảm bảo so sánh công bằng.

---

### 11. Vì sao chưa dùng YOLO hoặc Object Detection ngay từ giai đoạn này?

Phạm vi đề tài hiện tại được giới hạn ở bài toán phân loại ảnh đơn giản
hơn: một ảnh lá đã được chụp sẵn, mô hình chỉ cần đưa ra một nhãn bệnh.
YOLO và Object Detection giải quyết một bài toán khác và phức tạp hơn:
định vị (localize) vị trí của lá hoặc vùng tổn thương trong một ảnh có
thể chứa nhiều đối tượng hoặc nền phức tạp. Việc giới hạn phạm vi giúp
nhóm tập trung làm tốt và so sánh kỹ ba kiến trúc CNN cho bài toán phân
loại trong thời gian của môn học. Object Detection được ghi nhận như một
hướng phát triển tương lai khi đề tài có thêm thời gian/dữ liệu phù hợp
(ảnh có nhãn bounding box).

---

### 12. Mô hình này có thể triển khai thực tế (deploy) cho nông dân sử dụng không?

Ở giai đoạn hiện tại, đây là một dự án học thuật nhằm so sánh các kiến
trúc CNN, **chưa** phải một sản phẩm sẵn sàng triển khai. Trước khi triển
khai thực tế, cần thêm nhiều bước ngoài phạm vi đề tài: kiểm thử trên ảnh
chụp thực tế ngoài đồng ruộng (không chỉ ảnh dataset), xây dựng giao diện
người dùng, đánh giá độ trễ và tài nguyên trên thiết bị thực tế (đặc biệt
quan trọng nếu dùng MobileNetV2 cho thiết bị di động), và quan trọng
nhất — phối hợp với chuyên gia nông nghiệp để xác nhận độ tin cậy trước
khi đưa vào sử dụng rộng rãi. Đây là lý do nhóm luôn nhấn mạnh mô hình chỉ
là công cụ hỗ trợ tham khảo.

---

### 13. Mô hình huấn luyện trên ảnh dataset (thường chụp trong điều kiện kiểm soát) có hoạt động tốt trên ảnh chụp ngoài đồng ruộng thực tế không?

Đây là rủi ro về *domain shift* — sự khác biệt giữa điều kiện dữ liệu
huấn luyện và điều kiện sử dụng thực tế (ánh sáng, nền, góc chụp, độ
phân giải camera...). Nhóm chưa có dữ liệu thật ngoài đồng ruộng để kiểm
chứng trong phạm vi đề tài này, nên đây được ghi nhận như một hạn chế rõ
ràng (xem Mục "Rủi ro và hạn chế" trong báo cáo) thay vì một điều nhóm có
thể khẳng định là hoạt động tốt hay không. Một số kỹ thuật tăng cường dữ
liệu (thay đổi độ sáng, góc xoay...) có thể giúp giảm phần nào rủi ro
này, nhưng không loại bỏ hoàn toàn.

---

### 14. Nhóm phát hiện overfitting (quá khớp) như thế nào?

Overfitting thường được nhận diện khi loss/accuracy trên tập huấn luyện
tiếp tục cải thiện nhưng loss trên tập xác thực không cải thiện hoặc bắt
đầu tăng trở lại — tức khoảng cách giữa đường cong tập huấn luyện và tập
xác thực ngày càng lớn. Nhóm dự kiến theo dõi điều này qua các đường cong
huấn luyện (training curves) được lưu lại từ mỗi lần chạy, kết hợp với
callback EarlyStopping (dừng huấn luyện khi loss trên tập xác thực không
cải thiện sau một số epoch) và ModelCheckpoint (chỉ lưu lại trọng số tốt
nhất theo tập xác thực). Các kỹ thuật như Dropout (Srivastava và cộng sự,
2014) và Batch Normalization (Ioffe và Szegedy, 2015) trong Custom CNN
cũng được dùng với mục đích giảm nguy cơ overfitting.

---

### 15. Kết quả "kỳ vọng" trong báo cáo có phải là kết quả thật không?

Không. Báo cáo đề xuất này được viết **trước khi** nhóm chạy thực nghiệm
trên Google Colab, nên mọi nội dung ở mục "Kết quả kỳ vọng" chỉ là suy
luận định tính dựa trên đặc điểm kỹ thuật đã công bố của các kiến trúc
liên quan (ví dụ MobileNetV2 thường có model nhỏ và inference nhanh nhờ
depthwise separable convolution). Nhóm cam kết theo nguyên tắc không bịa
số liệu: nếu chưa có kết quả thật, mọi tài liệu của nhóm đều ghi rõ
"CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ." Báo cáo cuối
kỳ sẽ trình bày số liệu thật và đối chiếu lại với các kỳ vọng này một
cách trung thực, kể cả khi kỳ vọng đó sai.

---

### 16. Vì sao notebook so sánh (04) không được phép tự "chạy bù" nếu thiếu một seed?

Vì tự điền hoặc suy diễn số liệu thiếu sẽ vi phạm trực tiếp nguyên tắc
toàn vẹn khoa học (scientific integrity) mà nhóm đặt ra cho đề tài này.
Theo `00_governance/EXPERIMENT_RULES.md` và `RESULT_REGISTRY.md`, nếu
một seed hoặc một file artifact bị thiếu, notebook so sánh phải báo lỗi
rõ ràng và dừng lại, để người dùng biết cần chạy lại đúng phần còn thiếu
trên Colab — thay vì để kết quả tổng hợp trông "đầy đủ" một cách giả tạo.

---

### 17. Vì sao toàn bộ huấn luyện phải chạy trên Google Colab mà không chạy trên máy cá nhân?

Đây là quy tắc nhóm tự đặt ra cho đề tài (xem
`00_governance/EXPERIMENT_RULES.md`), nhằm đảm bảo: (1) môi trường huấn
luyện đồng nhất, có GPU, giữa các thành viên nhóm; (2) không phụ thuộc
vào cấu hình máy cá nhân của từng người, tránh kết quả không tái lập
được; và (3) tách rõ ràng giữa công việc "nhẹ" có thể làm offline (soạn
notebook, viết báo cáo, kiểm tra cú pháp) và công việc huấn luyện/đánh
giá chính thức chỉ được thực hiện và xác minh trên Colab.
