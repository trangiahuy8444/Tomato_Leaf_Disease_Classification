# Kịch bản thuyết trình — Computer Vision

## Tổng quan

- **Thời lượng mục tiêu:** 12–14 phút (không vượt 15 phút)
- **Đối tượng:** Thầy cô, bạn học — có nền tảng Tin học cơ bản, chưa cần chuyên sâu Deep Learning
- **Thông điệp trung tâm:** Bài toán phân loại bệnh lá cà chua được giải quyết bằng một pipeline có kiểm soát rò rỉ dữ liệu; ba mô hình được so sánh công bằng; khung thí nghiệm đã sẵn sàng — kết luận về mô hình tốt nhất chỉ được đưa ra sau khi có kết quả full-mode chính thức.

---

## Slide 1 — Trang bìa

### Thời lượng
0:30

### Kịch bản nói

Thưa thầy cô và các bạn, em là Trần Gia Huy, mã số KHMT836012. Hôm nay em trình bày đề tài môn Computer Vision: *Ứng dụng Transfer Learning và so sánh các mô hình học sâu* trong bài toán phân loại bệnh trên lá cà chua.

Nói ngắn gọn, em xây dựng một hệ thống nhận vào ảnh lá và dự đoán loại bệnh hoặc lá khỏe, rồi so sánh hai hướng tiếp cận: một mô hình CNN tự xây dựng từ đầu và hai mô hình Transfer Learning — tức là tận dụng kiến thức đã học từ một tập ảnh lớn trước đó — rồi điều chỉnh cho bài toán lá cà chua.

### Câu nối
> Trước hết, em xin phép đi qua sáu phần chính của buổi trình bày.

---

## Slide 2 — Mục lục

### Thời lượng
0:30

### Kịch bản nói

Em sẽ bắt đầu từ bài toán thực tế: vì sao cần phân loại bệnh lá bằng ảnh. Sau đó em trình bày dữ liệu và cách em chia tập để tránh đánh giá quá lạc quan. Tiếp theo là ba mô hình được chọn, pipeline huấn luyện từ đầu đến cuối, và thiết kế thực nghiệm gồm chín lần chạy chính thức. Cuối cùng em nói về tiến độ hiện tại, những gì chưa thể kết luận, và hướng phát triển tiếp theo.

### Câu nối
> Em bắt đầu với bối cảnh của bài toán.

---

## Slide 3 — Bối cảnh

### Thời lượng
0:58

### Kịch bản nói

Khi một lá cà chua xuất hiện đốm, đổi màu hoặc xoăn lá, việc xác định đúng loại bệnh bằng mắt thường không phải lúc nào cũng đơn giản. Một số bệnh có biểu hiện khá giống nhau, đặc biệt ở giai đoạn đầu. Vì vậy, em đặt câu hỏi: liệu có thể dùng ảnh lá và một mô hình học sâu để hỗ trợ phân loại tự động hay không?

Trong đề tài này, em so sánh ba hướng trên cùng một bộ dữ liệu và cùng một quy trình đánh giá: Custom CNN học từ đầu, MobileNetV2 và EfficientNetB0 theo hướng Transfer Learning. Dữ liệu em dùng là bộ ảnh lá cà chua trên Kaggle, đã được gán nhãn sẵn. Ba mô hình khác nhau về cách học, nhưng đều đi qua cùng pipeline để phép so sánh có ý nghĩa.

### Câu nối
> Từ bối cảnh đó, em cụ thể hóa bài toán dưới dạng một bài toán phân loại ảnh đa lớp.

---

## Slide 4 — Bài toán & mục tiêu

### Thời lượng
0:58

### Kịch bản nói

Trên slide này, có thể thấy luồng xử lý tổng quát. Đầu vào là một ảnh màu của lá cà chua, được đưa về kích thước 224 nhân 224 pixel. Mô hình sẽ phân tích các đặc trưng hình ảnh — như màu sắc, kết cấu bề mặt, vùng tổn thương — rồi đưa ra một nhãn duy nhất trong mười lớp: chín loại bệnh và một loại lá khỏe.

Mục tiêu nghiên cứu không dừng ở việc xây một bộ phân loại, mà là so sánh công bằng giữa học từ đầu và Transfer Learning: hướng nào phù hợp hơn, và mô hình nào cân bằng tốt hơn giữa độ chính xác và chi phí tính toán — câu trả lời sẽ dựa trên thí nghiệm chính thức.

### Câu nối
> Để giải quyết bài toán này, yếu tố đầu tiên cần xem xét là dữ liệu.

---

## Slide 5 — Tổng quan dataset

### Thời lượng
1:05

### Kịch bản nói

Em sử dụng bộ dữ liệu ảnh lá cà chua trên Kaggle, gồm mười lớp: chín nhóm bệnh và lá khỏe. Ảnh gốc có kích thước 256 nhân 256 pixel, định dạng màu RGB. Sau khi tải về, em có 11.000 file và tất cả đều đọc được bình thường.

Sau các bước làm sạch — loại ảnh trùng lặp hoàn toàn và chuẩn hóa cách gom nhóm — em còn lại 10.853 ảnh trong bộ dữ liệu canonical dùng cho huấn luyện.

Em không dùng cách chia train và validation sẵn có của Kaggle. Lý do là trong bộ gốc, cùng một lá có thể có nhiều biến thể ảnh — ví dụ ảnh gốc và ảnh đã xoay hoặc lật — nằm ở cả tập huấn luyện lẫn tập kiểm tra. Khi đó mô hình gần như đã “nhìn thấy” lá đó rồi, nên điểm số có thể cao hơn thực tế. Em gọi hiện tượng này là rò rỉ dữ liệu — tức là thông tin từ tập kiểm tra vô tình lọt vào quá trình học hoặc chọn mô hình.

### Câu nối
> Nhưng với bộ dữ liệu này, số lượng ảnh chưa phải vấn đề quan trọng nhất; quan trọng hơn là cách chia dữ liệu để tránh đánh giá quá lạc quan.

---

## Slide 6 — Tiền xử lý & chia dữ liệu

### Thời lượng
1:10

### Kịch bản nói

Để khắc phục rò rỉ dữ liệu sau khi kiểm tra và loại ảnh trùng hoàn toàn, em gom các ảnh có cùng nguồn gốc thành một nhóm. Có thể hiểu đơn giản là một “gia đình ảnh”. Khi chia dữ liệu, cả gia đình này chỉ được nằm trong một tập duy nhất.

Sau quá trình làm sạch, em còn 10.853 ảnh: khoảng 7.600 ảnh train, 1.600 validation và 1.600 test. Kiểm tra cuối cùng cho kết quả không có nhóm nguồn nào đi xuyên qua các tập.

Sau đó, ảnh được resize về 224 nhân 224. Các phép augmentation như lật, xoay nhẹ và zoom chỉ áp dụng cho tập train. Quan trọng là bộ chia này được cố định và dùng chung cho cả ba mô hình.

### Câu nối
> Slide tiếp theo cho thấy phân bố mười lớp sau khi chia tập.

---

## Slide 7 — Phân bố lớp theo tập chia

### Thời lượng
0:40

### Kịch bản nói

Sau khi chia tập, em kiểm tra phân bố của mười lớp — chín loại bệnh và lá khỏe — trên cả ba tập train, validation và test. Nhìn chung, các lớp được phân bố tương đối cân bằng giữa ba tập, không có lớp nào bị thiếu hẳn ở validation hay test. Nếu một lớp hiếm chỉ xuất hiện ở train mà không có ở test, việc đánh giá mô hình trên lớp đó sẽ không đáng tin.

### Câu nối
> Sau khi cố định được một bộ dữ liệu đáng tin cậy, em chuyển sang câu hỏi chính về mô hình: nên học đặc trưng từ đầu hay tận dụng kiến thức đã có?

---

## Slide 8 — Tổng quan giải pháp đề xuất

### Thời lượng
1:15

### Kịch bản nói

Sơ đồ trên slide cho thấy hai nhánh chính. Nhánh bên trái là Custom CNN: mô hình tự xây, học cách nhận dạng hình ảnh chỉ từ dữ liệu lá cà chua.

Nhánh bên phải là Transfer Learning. Ở đây, mô hình đã được huấn luyện trước trên ImageNet — một tập ảnh rất lớn với hàng triệu ảnh thuộc nhiều loại đối tượng — nên đã biết các đặc trưng cơ bản như cạnh, hình dạng và kết cấu. Em giữ phần lớn kiến thức đó, rồi thay phần đầu ra để phân loại đúng mười loại bệnh lá cà chua.

Với Transfer Learning, em huấn luyện theo hai giai đoạn. Giai đoạn một: giữ nguyên phần đã học sẵn, chỉ huấn luyện lớp phân loại mới. Giai đoạn hai — gọi là fine-tuning: mở khóa một phần mạng để điều chỉnh tinh hơn cho bài toán lá cà chua.

Cả hai nhánh cùng đầu ra mười lớp, cùng bộ dữ liệu đóng băng, cùng ba seed và cùng cách đánh giá.

### Câu nối
> Từ hai hướng tiếp cận đó, em chọn ba mô hình cụ thể để tạo thành ba điểm so sánh.

---

## Slide 9 — Ba mô hình nghiên cứu

### Thời lượng
1:15

### Kịch bản nói

Trong nghiên cứu này, em chọn ba mô hình với ba vai trò khác nhau.

Đầu tiên là Custom CNN. Đây là mô hình em tự xây dựng và huấn luyện từ đầu, đóng vai trò baseline để trả lời câu hỏi: nếu chỉ học từ dữ liệu hiện có thì mô hình đạt được mức nào?

Hai mô hình còn lại sử dụng Transfer Learning. MobileNetV2 đại diện cho hướng mô hình nhẹ và tiết kiệm tài nguyên. EfficientNetB0 đại diện cho hướng ưu tiên cân bằng giữa hiệu năng và chi phí tính toán.

Như vậy, phép so sánh của em không chỉ là ba cái tên mô hình, mà là ba lựa chọn: học từ đầu, Transfer Learning theo hướng nhẹ, và Transfer Learning theo hướng ưu tiên hiệu năng.

Hai mô hình Transfer Learning được huấn luyện qua hai giai đoạn: đầu tiên giữ cố định backbone, sau đó fine-tune để thích nghi tốt hơn với ảnh lá cà chua.

Ở thời điểm hiện tại em chưa có kết quả full-mode, vì vậy em chưa đưa ra kết luận mô hình nào tốt nhất.

### Câu nối
> Ba mô hình khác nhau về kiến trúc, nhưng để so sánh có ý nghĩa, chúng phải đi qua cùng một pipeline.

---

## Slide 10 — Pipeline thực thi end-to-end

### Thời lượng
1:15

### Kịch bản nói

Bước đầu là phân tích và làm sạch dữ liệu — phần em vừa trình bày — rồi đóng băng thành bộ manifest cố định. Từ đó, dữ liệu đi qua tiền xử lý và agumentation, rẽ vào ba nhánh mô hình: Custom CNN, MobileNetV2, EfficientNetB0.

Trong quá trình huấn luyện, em theo dõi tập validation và lưu checkpoint tốt nhất — phiên bản mô hình có lỗi validation thấp nhất. Sau khi checkpoint đã chốt cho từng seed, mô hình mới được đánh giá trên tập test đúng một lần.

Em lặp mỗi mô hình với ba seed khác nhau: 42, 123 và 2026. Cuối cùng, em gộp ba lần chạy và so sánh bằng Macro F1.

Em cũng đã chạy thử pipeline ở chế độ rút gọn — gọi là smoke test — để xác nhận mọi bước từ huấn luyện đến xuất kết quả đều chạy được. Các số liệu từ lần thử đó chỉ dùng để kiểm tra kỹ thuật.

### Câu nối
> Pipeline cho biết thứ tự xử lý; còn slide tiếp theo cho thấy những nguyên tắc em dùng để đảm bảo phép so sánh là công bằng.

---

## Slide 11 — Thiết kế huấn luyện & đánh giá

### Thời lượng
1:05

### Kịch bản nói

Để phép so sánh có ý nghĩa, em khóa protocol trước khi chạy thí nghiệm chính thức.

Ba mô hình dùng cùng dữ liệu, cùng kích thước đầu vào và cùng ba seed. Một số cấu hình kỹ thuật như batch size, optimizer và số epoch tối đa được trình bày ở bảng bên trái.

Quá trình huấn luyện học trên train, checkpoint được chọn dựa trên validation, còn test chỉ được đánh giá sau khi checkpoint đã cố định.

Chỉ số so sánh chính là Macro F1 trung bình trên ba seed, kèm độ lệch chuẩn. Có nghĩa là em tính chất lượng dự đoán cho từng loại bệnh rồi lấy trung bình, để mỗi lớp đều có vai trò ngang nhau trong kết quả cuối.

Ngoài ra em vẫn tính Accuracy, weighted F1 và kết quả từng lớp để phân tích chi tiết hơn.

### Câu nối
> Từ protocol này, thiết kế thực nghiệm được hình thành rất rõ: ba mô hình nhân với ba seed.    

---

## Slide 12 — Thiết kế thực nghiệm

### Thời lượng
1:08

### Kịch bản nói

Ba mô hình, mỗi mô hình chạy với ba seed, tổng cộng chín thí nghiệm full-mode chính thức. Custom CNN tối đa 80 epoch; MobileNetV2 và EfficientNetB0 mỗi mô hình hai giai đoạn, tối đa 30 cộng 30 epoch.

Tại thời điểm báo cáo, em chưa thực nghiệm. Em đã chạy smoke test cho cả chín cấu hình và mọi pipeline đều PASS về mặt kỹ thuật.

### Câu nối
> Vậy đến thời điểm hiện tại, phần nào đã hoàn thành và phần nào còn chờ chạy chính thức?

---

## Slide 13 — Kết quả & so sánh mô hình

### Thời lượng
0:55

### Kịch bản nói

Đến thời điểm hiện tại, phần nền tảng của nghiên cứu đã hoàn thành: dữ liệu đã được làm sạch và chia lại có kiểm soát leakage, protocol so sánh ba mô hình đã được khóa, và toàn bộ pipeline đã vượt qua kiểm tra kỹ thuật với chín cấu hình.

Phần chưa hoàn thành là chín lượt huấn luyện full-mode chính thức. Vì vậy, trong báo cáo này em chưa đưa ra bảng xếp hạng hay kết luận mô hình nào tốt nhất.

Sau khi có kết quả chính thức, em sẽ phân tích theo năm bước: trước hết so sánh Macro F1 trung bình và độ ổn định qua ba seed; sau đó đi xuống từng lớp bệnh, xem confusion matrix, kiểm tra các trường hợp dự đoán sai, và cuối cùng đánh giá trade-off giữa hiệu năng và độ phức tạp.

Như vậy, trạng thái hiện tại là: phương pháp và pipeline đã sẵn sàng; kết luận thực nghiệm sẽ chỉ được đưa ra sau khi hoàn tất full-mode.

### Câu nối
> Từ trạng thái đó, em có thể rút ra các kết luận ở mức phương pháp, nhưng chưa thể kết luận mô hình nào tốt nhất.

---

## Slide 14 — Kết luận & hạn chế

### Thời lượng
1:08

### Kịch bản nói

Em tóm lại ba điểm có thể kết luận ở giai đoạn hiện tại.

Thứ nhất, em đã xây dựng bộ chia dữ liệu canonical với kiểm soát rò rỉ nhóm nguồn — 10.853 ảnh, không có nhóm nào xuyên qua train, validation và test.

Thứ hai, em đã khóa protocol so sánh công bằng cho ba mô hình: cùng dữ liệu, cùng seed, cùng cách chọn checkpoint theo validation, và test tách biệt khỏi quá trình chọn mô hình.

Thứ ba, pipeline huấn luyện và đánh giá đã qua xác thực kỹ thuật và sẵn sàng cho thí nghiệm full-mode chính thức.

Vì chưa có kết quả full-mode, em chưa thể kết luận Transfer Learning có tốt hơn Custom CNN hay không, cũng chưa thể nói MobileNetV2 hay EfficientNetB0 là mô hình tốt nhất.

Về hạn chế: dữ liệu đến từ Kaggle; em không có điều kiện tự thu thập ảnh chụp thực tế ngoài đồng vì sống ở thành phố; chưa có Grad-CAM; và chưa có số liệu test chính thức để so sánh khoa học. Kết luận hiện tại là kết luận về phương pháp và mức độ sẵn sàng.

### Câu nối
> Những hạn chế này cũng chính là các hướng phát triển tiếp theo của đề tài.

---

## Slide 15 — Hướng phát triển

### Thời lượng
0:35

### Kịch bản nói

Về hướng đi tiếp: bước trước mắt là hoàn tất chín thí nghiệm full-mode và điền kết quả thật vào khung so sánh đã chuẩn bị. Sau đó em sẽ phân tích lỗi chi tiết và thêm Grad-CAM để xem mô hình thực sự tập trung vào vùng nào trên lá khi đưa ra dự đoán. 

Đánh giá trên dataset khác.

Em cũng muốn nghiên cứu nén mô hình để giảm dung lượng, hướng tới triển khai trên thiết bị di động.

### Câu nối
> Em xin kết thúc phần trình bày và cảm ơn thầy cô cùng các bạn.

---

## Slide 16 — Cảm ơn & Q&A

### Thời lượng
0:20

### Kịch bản nói

Em xin cảm ơn thầy và các bạn đã lắng nghe. Em sẵn sàng nhận câu hỏi và góp ý.

---

## Bảng thời lượng

| Slide | Nội dung | Thời lượng | Tích lũy |
|-------|----------|------------|----------|
| 1 | Trang bìa | 0:30 | 0:30 |
| 2 | Mục lục | 0:30 | 1:00 |
| 3 | Bối cảnh | 0:58 | 1:58 |
| 4 | Bài toán & mục tiêu | 0:58 | 2:56 |
| 5 | Tổng quan dataset | 1:05 | 4:01 |
| 6 | Tiền xử lý & chia dữ liệu | 1:10 | 5:11 |
| 7 | Phân bố lớp theo tập chia | 0:40 | 5:51 |
| 8 | Tổng quan giải pháp đề xuất | 1:15 | 7:06 |
| 9 | Ba mô hình nghiên cứu | 1:15 | 8:21 |
| 10 | Pipeline thực thi end-to-end | 1:15 | 9:36 |
| 11 | Thiết kế huấn luyện & đánh giá | 1:05 | 10:41 |
| 12 | Thiết kế thực nghiệm | 1:08 | 11:49 |
| 13 | Kết quả & so sánh mô hình | 0:55 | 12:44 |
| 14 | Kết luận & hạn chế | 1:08 | 13:52 |
| 15 | Hướng phát triển | 0:35 | 14:27 |
| 16 | Cảm ơn & Q&A | 0:20 | 14:47 |

**Tổng ước tính:** ~14 phút 47 giây (nằm trong mục tiêu 12–15 phút).

---

## 5 nguyên tắc khi trình bày

1. **Không đọc nguyên bullet trên slide** — giải thích bằng lời nói tự nhiên, chỉ nhìn slide khi cần chỉ sơ đồ hoặc số liệu.
2. **Nhìn khán giả** ở các điểm then chốt: slide 6 (chia dữ liệu), slide 10 (công bằng đánh giá), slide 13 (kết luận).
3. **Chỉ tay vào sơ đồ** khi giải thích luồng — slide 4, 7, 9 — không lướt qua quá nhanh.
4. **Giảm tốc ở slide 6** — nhấn câu chuyện leakage → nhóm nguồn → 0 crossing → split chung; không dừng lại giải thích train/val/test.
5. **Không xin lỗi vì chưa có kết quả** — nêu trạng thái dự án một cách trung thực, tự tin: khung đã sẵn sàng, số liệu sẽ có sau full-mode.

---

## Câu hỏi có khả năng được hỏi

### 1. Vì sao không dùng split gốc của Kaggle?

Trong bộ gốc, cùng một lá có thể có nhiều biến thể ảnh nằm ở cả train lẫn test. Mô hình gần như đã thấy lá đó rồi nên điểm số cao hơn thực tế. Em chia lại theo nhóm nguồn để mỗi nhóm chỉ nằm trong một tập.

### 2. Vì sao chọn Macro F1?

Vì có mười lớp và một số lớp có thể khó hơn. Accuracy có thể cao nếu mô hình chỉ giỏi ở lớp đông. Macro F1 tính điểm cho từng lớp rồi lấy trung bình — mỗi bệnh được coi trọng như nhau.

### 3. Vì sao chạy 3 seed?

Một lần chạy có thể may mắn hoặc không may do khởi tạo ngẫu nhiên. Ba seed giúp xem kết quả trung bình và độ ổn định — quan trọng khi so sánh mô hình.

### 4. Vì sao chọn MobileNetV2 và EfficientNetB0?

MobileNetV2 đại diện hướng nhẹ, phù hợp triển khai thiết bị hạn chế. EfficientNetB0 đại diện hướng cân bằng hiệu năng và chi phí. Cả hai là backbone Transfer Learning phổ biến, có pretrained weights sẵn.

### 5. Transfer Learning có chắc chắn tốt hơn Custom CNN không?

Chưa thể kết luận. Đó chính là câu hỏi của thí nghiệm. Em chỉ khóa cách so sánh công bằng; kết quả sẽ có sau chín lần chạy full-mode.

### 6. Vì sao chưa có kết quả full-mode?

Huấn luyện full-mode cần GPU Colab và thời gian đáng kể cho chín thí nghiệm. Em đã hoàn thành phần dữ liệu, thiết kế và xác thực pipeline; bước tiếp theo là chạy thí nghiệm chính thức theo thứ tự đã lên kế hoạch.

### 7. Smoke test khác full-mode như thế nào?

Smoke test chạy trên tập con nhỏ, ít epoch — chỉ để kiểm tra code và pipeline từ đầu đến cuối có lỗi không. Full-mode dùng toàn bộ dữ liệu và đủ epoch; chỉ full-mode mới cho kết quả khoa học.

### 8. Data leakage trong dataset này xảy ra như thế nào?

Khi ảnh cùng nguồn — cùng một lá hoặc biến thể của lá đó — nằm ở cả train và test. Mô hình học từ biến thể trong train rồi gặp biến thể tương tự trong test nên dự đoán dễ hơn thực tế.

### 9. Vì sao test set không được dùng để chọn checkpoint?

Vì test phải đại diện cho dữ liệu mới mà mô hình chưa từng “nhìn thấy” trong quá trình ra quyết định. Nếu dùng test để chọn mô hình, test không còn độc lập và điểm số không còn phản ánh khả năng tổng quát thật.

### 10. Nếu hai mô hình có Macro F1 gần nhau thì chọn mô hình nào?

Theo quy tắc đã đăng ký trước: ưu tiên Macro F1 trung bình trên ba seed; nếu gần bằng, xét thêm độ ổn định giữa các seed, kích thước mô hình và chi phí huấn luyện — không chọn theo một lần chạy may mắn.
