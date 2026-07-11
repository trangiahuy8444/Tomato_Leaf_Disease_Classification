# DECISION_LOG.md — Log quyết định kỹ thuật

Mỗi mục ghi: ngày, quyết định, lý do, ảnh hưởng. Không xóa mục cũ; nếu một
quyết định bị thay đổi, thêm mục mới ghi rõ "Thay thế quyết định ngày ...".

---

## 2026-06-21 — Khởi tạo dự án trong thư mục mới, không đụng file cũ

**Quyết định:** Toàn bộ dự án nằm trong
`Deep Learning/Tomato_Leaf_Disease_Classification/`. Không chỉnh sửa, đổi
tên, di chuyển hoặc xóa các notebook/tài liệu hiện có trong `Deep Learning/`
(`01_session01_introduction_numpy_practice.ipynb`,
`02_session02_neural_network_backprop_keras_mnist.ipynb`,
`gnn_1_month_learning_plan/`, `README.md` gốc, v.v.).

**Lý do:** Yêu cầu rõ trong master prompt — đây là dự án mới, độc lập với
nội dung học tập đã có.

**Ảnh hưởng:** Không có rủi ro ghi đè. Nếu cần tạo file trùng tên trong
tương lai ở thư mục dự án mới, áp dụng quy tắc `_v2`, `_v3`.

---

## 2026-06-21 — Skill `/latex-beamer-generator` thiếu template gốc → dùng fallback

**Quyết định:** Skill `latex-beamer-generator` yêu cầu đọc bắt buộc ba file
SOP tại `/Users/huytran/Documents/Claude/Skill/Template/shared/`
(`BEAMER_SOP.md`, `colors.tex`, `math-macros.tex`). Đã kiểm tra: thư mục
`/Users/huytran/Documents/Claude/Skill/` tồn tại nhưng **không có** thư mục
con `Template/`. Người dùng đã xác nhận (qua câu hỏi lựa chọn) cho phép
Claude tự tạo một bản **fallback** LaTeX report + Beamer style hợp lý cho
đề tài học thuật, song ngữ, thay vì dừng lại chờ template.

**Lý do:** Người dùng chưa có sẵn template/SOP riêng; việc dừng toàn bộ
phần báo cáo/slide để chờ sẽ làm trễ tiến độ báo cáo đề xuất (hạn
27/06/2026).

**Ảnh hưởng:**
* `reports/proposed_solution/`, `reports/final_report/`,
  `reports/final_presentation/` dùng một bộ `preamble`/style fallback tự
  thiết kế (font hỗ trợ tiếng Việt qua XeLaTeX + `fontspec` +
  `polyglossia`/`babel`, màu sắc trung tính, không phụ thuộc file ngoài).
* Mọi file LaTeX được tạo sẽ ghi rõ trong phần comment đầu file:
  `% FALLBACK STYLE — chưa có BEAMER_SOP.md/colors.tex/math-macros.tex gốc
  của người dùng. Có thể thay thế khi người dùng cung cấp template.`
* Nếu người dùng cung cấp template thật sau này, cần làm lại bước biên
  dịch theo đúng workflow skill (đọc SOP → áp dụng màu/macro → tạo lại).
* Không tự bịa nội dung khoa học, citation hoặc số liệu — fallback chỉ
  ảnh hưởng đến **hình thức trình bày**, không ảnh hưởng đến nội dung.

---

## 2026-06-21 — Môi trường local của Claude không có conda env `ML` thật

**Quyết định:** Claude thực hiện các tác vụ "local" (tạo file, kiểm tra
JSON/syntax) trong sandbox Linux riêng (Python 3.10 hệ thống), không có
quyền truy cập terminal thật hoặc conda env `ML` của người dùng.

**Lý do:** Minh bạch về giới hạn công cụ, tránh ngộ nhận rằng Claude đã
"kiểm tra trong môi trường ML" theo đúng nghĩa người dùng yêu cầu.

**Ảnh hưởng:** Người dùng cần tự chạy `conda activate ML && python
--version && which python` trên máy mình nếu muốn xác nhận môi trường thật
trước khi mở notebook bằng Jupyter local (chỉ xem/soạn). Ghi chi tiết tại
`environment_local_notes.md`.

---

## 2026-06-21 — Xử lý dataset có sẵn cấu trúc chia tập (presplit: train/valid/...)

**Quyết định:** `src/data_utils.py` thêm hàm `detect_class_layout()` chạy
TRƯỚC `build_inventory()`, tự phân loại cấu trúc thư mục lớp thành hai dạng:
"flat" (thư mục con cấp 1 = lớp, chứa ảnh trực tiếp) hoặc "presplit" (thư mục
con cấp 1 là nhóm chia tập có sẵn — ví dụ `train/`, `valid/` — chứa thư mục
con cấp 2 mới là lớp thật). Nếu cấu trúc không rơi rõ vào một trong hai dạng
trên (trộn lẫn, hoặc một nhóm không có ảnh trực tiếp lẫn không có thư mục
con hợp lệ), hàm `raise ValueError` và DỪNG lại — không tự đoán.

Quan trọng: dù dataset có sẵn nhóm chia tập (`presplit`), nhóm đó **chỉ dùng
để định vị đúng thư mục lớp** (tránh hiểu sai "train"/"valid" là tên bệnh).
`relative_path` trong inventory vẫn giữ nguyên đường dẫn thật (bao gồm tên
nhóm gốc) để truy vết, nhưng split chính thức 70/15/15
(`group_aware_stratified_split`) luôn được **xây lại từ đầu trên toàn bộ ảnh
đã gộp từ mọi nhóm**, không giữ nguyên split gốc của nguồn dữ liệu.

**Lý do:** Yêu cầu rõ trong master prompt (Phần B): không hard-code cấu trúc
thư mục, và nếu dataset đã có train/val sẵn vẫn phải xây inventory đầy đủ và
rebuild split 70/15/15 chính thức, trừ khi có lý do học thuật cụ thể (không
có lý do nào được đưa ra ở đây, nên áp dụng quy tắc mặc định: rebuild). Lý do
kỹ thuật bổ sung: chia tập gốc của nguồn dữ liệu (nếu có) không đảm bảo
group-aware theo exact-duplicate, không đảm bảo seed/tỉ lệ tái lập được theo
quy ước riêng của dự án này (`SPLIT_SEED=42`, 70/15/15).

**Ảnh hưởng:** `build_inventory()` không còn giả định thư mục con cấp 1 luôn
là lớp — class_name lấy từ tên thư mục lớp thật (bất kể độ sâu), class_index
gán theo thứ tự alphabet của toàn bộ tên lớp duy nhất trên mọi nhóm (đảm bảo
cùng lớp ở `train/` và `valid/` nhận đúng một class_index). Đã kiểm tra bằng
fixture tổng hợp (không phải dataset Kaggle thật) mô phỏng cấu trúc
`train/`+`valid/`, bao gồm: 1 exact duplicate xuyên nhóm, 1 label conflict
xuyên nhóm, 1 ảnh lỗi — toàn bộ pipeline (inventory → exact-dup → conflict →
near-dup → split → leakage validation) cho kết quả đúng, không có lớp nào bị
hiểu sai thành tên nhóm chia tập.

---

## 2026-06-21 — Nhúng (embed) `src/` vào trong `00_dataset_eda.ipynb` qua `%%writefile`

**Quyết định:** Notebook `00_dataset_eda.ipynb` không import trực tiếp
`src/reproducibility.py`, `src/data_utils.py`, `src/visualization_utils.py`
từ thư mục dự án trên Colab. Thay vào đó, notebook chứa các cell
`%%writefile` ghi lại TOÀN BỘ nội dung (bản sao chính xác, không sửa logic)
của ba file này vào một package cục bộ `eda_src/` được tạo tại runtime
(`/content/eda_src/` hoặc tương đương), rồi import từ `eda_src`.

**Lý do:** Yêu cầu bắt buộc "Runtime → Run all" chạy được từ đầu đến cuối mà
KHÔNG cần người dùng tự tải/upload riêng thư mục `src/` lên Colab (Colab chỉ
nhận 1 file `.ipynb` khi upload qua "File → Upload notebook", không tự kèm
các file khác trong cùng thư mục dự án). Nhúng trực tiếp loại bỏ một bước
thủ công có thể gây lỗi (sai đường dẫn, thiếu file, version lệch giữa
`src/` và bản trên Colab).

**Ảnh hưởng:** Có sự trùng lặp code có chủ đích giữa `src/*.py` (dùng để
kiểm tra cú pháp/logic ở local) và nội dung text nhúng trong notebook. Mỗi
khi `src/data_utils.py`/`reproducibility.py`/`visualization_utils.py` được
sửa ở các giai đoạn sau, PHẢI đồng bộ lại nội dung nhúng trong notebook
tương ứng — nếu không, hai bản sẽ lệch nhau và logic chạy trên Colab có thể
khác logic đã kiểm tra ở local. Ghi chú nhắc đồng bộ này được đặt trong
chính cell `%%writefile` của notebook.

---

## 2026-06-21 — Ngưỡng "ảnh hưởng đáng kể" cho label conflict (SHA256 trùng, nhãn khác)

**Quyết định:** Khi `detect_label_conflicts()` tìm thấy các exact-duplicate
group có nhiều `class_name` khác nhau, quy tắc xử lý theo số ảnh bị ảnh
hưởng so với tổng số ảnh của dataset:

* Nếu tổng số ảnh nằm trong các group xung đột chiếm **dưới 5%** tổng số ảnh
  toàn dataset: notebook cảnh báo rõ trong `run_log.txt`, xuất
  `duplicate_label_conflicts.csv`, và loại các group này khỏi split chính
  thức (không tự sửa nhãn, không tự xóa file) — tiếp tục chạy hết notebook.
* Nếu tổng số ảnh nằm trong các group xung đột chiếm **từ 5% trở lên**:
  notebook DỪNG lại sau khi xuất `duplicate_label_conflicts.csv`, không tự
  quyết định loại bỏ, và yêu cầu người dùng xem xét thủ công trước khi tiếp
  tục (vì ảnh hưởng đến tỉ lệ split/class balance đủ lớn để cần con người
  quyết định, không chỉ là ngoại lệ nhỏ).

Ngưỡng `5%` là **ngưỡng kỹ thuật do nhóm tự đặt trước khi thấy dữ liệu thật**
(tương tự cách đặt ngưỡng `0.005` ở [[MODEL_SELECTION_POLICY]] Mục 3.1),
không phải ngưỡng có cơ sở thống kê.

**Lý do:** Master prompt yêu cầu rõ: xung đột nhãn không được tự động sửa
hoặc tự động xóa, phải cảnh báo và loại khỏi split chính thức cho đến khi
xem xét, hoặc dừng lại nếu ảnh hưởng đáng kể — nhưng không định nghĩa cụ thể
"đáng kể" là bao nhiêu. Cần một ngưỡng cụ thể, đặt trước khi chạy trên
dataset thật để tránh tình huống tự ý hạ/nâng ngưỡng sau khi đã biết số liệu
thật nhằm "cho qua" hoặc "buộc dừng" theo ý muốn chủ quan.

**Ảnh hưởng:** Logic này được cài trong notebook `00_dataset_eda.ipynb` ở
bước xử lý label conflict. Nếu sau khi chạy trên dataset Kaggle thật, ngưỡng
5% tỏ ra không phù hợp (quá chặt/quá lỏng), việc thay đổi ngưỡng phải được
ghi thành một mục mới tại đây, có ngày và lý do cụ thể — không sửa lặng lẽ.

---

## 2026-06-22 — Sửa lỗi schema rỗng trong `near_duplicate_candidates()`

**Quyết định:** Khi hoàn thiện `notebooks/00_dataset_eda.ipynb` (Giai đoạn
3A), phát hiện lỗi trong `src/data_utils.py::near_duplicate_candidates()`:
khi không tìm thấy candidate pair nào (`rows` rỗng), đoạn code cũ tạo
`pd.DataFrame(rows, columns=None)` rồi chỉ gán thêm cột `"sampled"` — kết quả
là DataFrame trả về CHỈ có 1 cột (`sampled`), thiếu 7 cột còn lại
(`image_id_a`, `image_id_b`, `relative_path_a`, `relative_path_b`,
`class_name_a`, `class_name_b`, `hamming_distance`). Nếu trường hợp này xảy
ra trên dataset thật (dataset rất "sạch", không có near-duplicate nào ở
ngưỡng hiện tại), `near_duplicate_candidates.csv` sẽ có schema sai.

**Lý do:** Đây là lỗi logic thật (edge case rỗng không được xử lý đúng),
không phải thay đổi thiết kế. Sửa: luôn khai báo đủ 7 cột khi tạo
`pd.DataFrame(rows, columns=[...])` (bỏ `if rows else None`), sau đó gán
`candidates_df["sampled"] = sampled` vô điều kiện — pandas cho phép gán một
giá trị scalar vào cột mới của DataFrame 0 dòng mà không lỗi.

**Ảnh hưởng:** `near_duplicate_candidates.csv` luôn có đúng 8 cột
(`image_id_a, image_id_b, relative_path_a, relative_path_b, class_name_a,
class_name_b, hamming_distance, sampled`) dù có 0 hay nhiều candidate pair.
Không ảnh hưởng hành vi ở trường hợp `rows` không rỗng (đã đúng từ trước).

---

## 2026-06-22 — Near-duplicate KHÔNG được dùng để gộp nhóm khi chia split

**Quyết định:** `group_aware_stratified_split()` chỉ dùng
`exact_duplicate_group` (SHA256) làm đơn vị không thể tách khi chia
70/15/15. `near_duplicate_candidate_group` (từ perceptual hash) CHỈ mang
tính chẩn đoán/cảnh báo (xuất ra `near_duplicate_candidates.csv` và
`near_duplicate_contact_sheet.png` để người xem xét thủ công) — KHÔNG được
dùng làm ràng buộc khi gán group vào train/val/test.

**Lý do:** Near-duplicate dựa trên ngưỡng Hamming distance xấp xỉ (có false
positive/negative, xem docstring `near_duplicate_candidates`), không phải
quan hệ "chắc chắn cùng nguồn" như exact-duplicate (SHA256 trùng tuyệt đối).
Dùng near-duplicate để ép gộp nhóm khi chia split có thể loại oan nhiều ảnh
hợp lệ khỏi một split chỉ vì bị nhận nhầm near-duplicate với ảnh ở split
khác. Master prompt cho phép (không bắt buộc) dùng near-duplicate group hỗ
trợ chia split nếu nêu rõ đây là lựa chọn bảo toàn (conservative) kèm hạn
chế — nhóm chọn KHÔNG dùng, để tránh rủi ro loại oan dữ liệu hợp lệ trước khi
dataset thật được xem qua lần nào.

**Ảnh hưởng:** Nếu sau khi xem `near_duplicate_contact_sheet.png` trên
dataset thật, người dùng thấy số lượng near-duplicate giữa train/test đủ lớn
để lo ngại leakage ngữ nghĩa, cần ghi mục mới tại đây nêu rõ quyết định đổi
sang dùng near-duplicate group khi split — không tự ý đổi mà không ghi log.

---

## 2026-06-22 — Bugfix `00_dataset_eda_v2.ipynb`: tạo `eda_src/` trước khi ghi, mount Drive an toàn

**Quyết định:** Người dùng đã chạy `notebooks/00_dataset_eda.ipynb` (v1)
trên Google Colab thật và gặp 2 lỗi runtime:

1. `FileNotFoundError: eda_src/reproducibility.py` tại cell
   `%%writefile eda_src/reproducibility.py` — do `%%writefile` không tự tạo
   thư mục cha.
2. `ValueError: Mountpoint must not already contain files` tại
   `drive.mount("/content/drive")` — do cell mount gọi vô điều kiện, không
   kiểm tra trạng thái mountpoint hiện tại, và một số cell trước đó đã tạo
   thư mục dưới đường dẫn Drive (`PROJECT_ROOT.mkdir(...)`) trước khi Drive
   được mount.

Theo đúng quy tắc versioning của dự án, KHÔNG sửa trực tiếp
`00_dataset_eda.ipynb`. Tạo `notebooks/00_dataset_eda_v2.ipynb` (sinh bằng
script `build_notebook_v2.py`, không hand-edit JSON) với hai thay đổi:

* Thêm cell tạo `eda_src/` (`Path.mkdir(parents=True, exist_ok=True)`,
  kèm `assert`) ngay trước ba cell `%%writefile`, và cell xác minh ngay
  sau ba cell đó.
* Thay cell mount vô điều kiện bằng logic an toàn, có thể chạy lại nhiều
  lần trong cùng runtime: helper `directory_is_empty`, `drive_is_ready`,
  `choose_clean_mountpoint` — không bao giờ xóa/di chuyển file đã có ở
  mountpoint; nếu mountpoint ưu tiên (`/content/drive`) đã có file cục bộ
  nhưng không phải Drive thật, tự chuyển sang mountpoint sạch khác
  (`/content/gdrive`, `/content/google_drive`, `/content/google_drive_{N}`).
  `PROJECT_ROOT` chỉ được gán và `mkdir` SAU khi mount đã xác nhận thành
  công (hoặc sau khi xác định `USE_GOOGLE_DRIVE = False`) — không còn cell
  nào tạo thư mục dưới `/content/drive` trước bước mount.

**Lý do:** Đây là lỗi vận hành thật phát hiện khi chạy trên Colab thật
(không phải thay đổi thiết kế tùy ý). Master prompt yêu cầu versioning
`_v2`/`_v3` thay vì ghi đè, và yêu cầu rõ phạm vi: chỉ sửa hai lỗi này,
không tiếp tục Giai đoạn 3B.

**Ảnh hưởng:** `notebooks/00_dataset_eda.ipynb` (v1) giữ nguyên, không
khuyến nghị dùng để chạy lại (xem cảnh báo trong
`documentation/COLAB_RUN_GUIDE_v2.md`). Mọi thay đổi tương tự (nếu
`src/*.py` được sửa ở giai đoạn sau) cần đồng bộ lại cả nội dung nhúng
trong v1 và v2 nếu cả hai còn được dùng — nhưng do v1 còn lỗi runtime, từ
nay nên coi `00_dataset_eda_v2.ipynb` là bản dùng để chạy thật, v1 chỉ giữ
làm lịch sử. Đã kiểm tra v2 qua 12 mục kiểm tra local (JSON hợp lệ, cú
pháp, không output/execution_count giả, thứ tự cell đúng, không tạo file
dưới Drive trước mount, không còn `drive.mount("/content/drive")` vô điều
kiện, không `rm -rf`/`shutil.rmtree`, module nhúng khớp 100% với `src/`)
và mô phỏng 3 kịch bản chọn mountpoint bằng thư mục `/tmp` cục bộ (không
phải kiểm thử Google Drive thật) — cả 3 kịch bản đúng như kỳ vọng.

---

## 2026-06-22 (tiếp) — Audit độc lập manifest v2 → INVALID_FOR_TRAINING (source-lineage leakage)

**Quyết định:** Người dùng đã chạy `notebooks/00_dataset_eda_v2.ipynb` thật
trên Colab với dataset Kaggle thật (`kaustubhb999/tomatoleaf`), tạo ra
`tomato_eda_artifacts.zip` (SHA256
`90ce5be2a66908048cf0e8c677feb9116cd1ec06464aeedb8ededce59502c361`), rồi tự
kiểm toán độc lập artifact này và đưa ra kết luận:
**`FAIL — KHÔNG ĐƯỢC DÙNG CÁC MANIFEST HIỆN TẠI ĐỂ HUẤN LUYỆN.`**

Claude đã giải nén và kiểm tra lại độc lập (không chỉ tin lời người dùng)
trực tiếp trên artifact thật (`/content` ↔ extract tại
`/tmp/tomato_audit/` trong sandbox của Claude, không phải dữ liệu mô
phỏng). Bốn lỗi được xác nhận đúng:

1. **Lỗi A — Source-lineage leakage**: nhiều file có tên dạng
   `<class>_original_<source-basename>_<augmentation-uuid>.<ext>` là biến
   thể augment của cùng một ảnh nguồn (SHA256 khác nhau nên các kiểm tra
   exact-duplicate hiện tại KHÔNG phát hiện được). Claude tự viết script
   parse tên file độc lập (không dùng lại số của người dùng) và chạy trên
   toàn bộ `dataset_inventory.csv` + 3 manifest thật: tìm được **509 nhóm
   nguồn (source group) có >1 ảnh, 293 nhóm bắt chéo ≥2 split, 886 ảnh nằm
   trong các nhóm bắt chéo** — quy mô lớn hơn số người dùng báo cáo (227 /
   123 / 364), nhưng cùng nguyên nhân gốc và xác nhận đúng ví dụ cụ thể
   người dùng nêu: file gốc
   `15f1e22a-9c70-4060-a275-fac10c196341___PSU_CG 2118.JPG` (lớp
   `Tomato_mosaic_virus`) có biến thể nằm ở CẢ BA split (train ×5, val ×1,
   test ×1) cùng lúc. Sự khác biệt về số lượng tuyệt đối (509/293/886 so
   với 227/123/364) nhiều khả năng do khác phạm vi đếm (ví dụ người dùng
   chỉ đếm nhóm có ít nhất một file mang nhãn `_original_`, còn Claude gộp
   mọi file có cùng nguồn quy về kể cả file "plain" không mang nhãn) —
   chưa quy kết chắc chắn nguyên nhân chênh lệch này, không ảnh hưởng đến
   kết luận chung: source-lineage leakage là có thật và đáng kể.
2. **Lỗi B — Near-duplicate connected component khổng lồ**: cấu hình hiện
   tại (`average_hash`, `hash_size=8`, `threshold=5`, `num_bands=4`) tạo ra
   1 connected component **đúng 2.475 ảnh, trải đều cả 10/10 lớp** (xác
   nhận chính xác số người dùng báo cáo bằng cách đọc trực tiếp cột
   `near_duplicate_candidate_group` trong `dataset_inventory.csv` thật).
3. **Lỗi C — Kiểm kê dataset không đầy đủ**: `run_log.txt` thật xác nhận
   notebook v2 chọn `raw_dataset/tomato/train` làm dataset root (dòng
   "Buoc 5: phat hien thu muc dataset thuc tai: .../raw_dataset/tomato/train")
   mà không kiểm tra các thư mục anh em khác (`val/`, `validation/`,
   `test/`, …) trong `raw_dataset/tomato/` — đúng như người dùng nêu.
4. **Lỗi D — Exact duplicate vẫn được tính trong evaluation**: xác nhận
   đúng 96 group exact-duplicate, 199 ảnh, 103 bản sao dư thừa (đọc trực
   tiếp `duplicate_exact_report.csv` thật).

Theo đúng quy tắc versioning của dự án, **KHÔNG sửa**
`notebooks/00_dataset_eda.ipynb` (v1) và **KHÔNG sửa**
`notebooks/00_dataset_eda_v2.ipynb`. Toàn bộ artifact hiện có trong
`tomato_eda_artifacts.zip` và mọi nơi đã giải nén từ nó được giữ **read-only
— không xóa, không sửa** (là bằng chứng của lần chạy INVALID, không phải
dữ liệu để tiếp tục dùng). Sẽ tạo `notebooks/00_dataset_eda_v3.ipynb` +
`documentation/COLAB_RUN_GUIDE_v3.md` với toàn bộ logic khắc phục 4 lỗi
trên (kiểm kê toàn bộ tree, `source_group_id` từ tên file, exact-dedup có
representative, split theo `source_group_id`, near-duplicate chỉ chẩn
đoán cùng lớp không transitive).

**Lý do:** Lỗi A (source-lineage leakage) là lỗi nghiêm trọng nhất: nếu
manifest hiện tại được dùng để huấn luyện, mô hình có thể "nhìn thấy" các
biến thể augment gần như giống ảnh test/val ngay trong tập train, làm sai
lệch (thường là thổi phồng) accuracy/F1 trên validation và test — vi phạm
trực tiếp nguyên tắc trung thực khoa học của [[EXPERIMENT_RULES]]. Lỗi B
cho thấy ngưỡng near-duplicate hiện tại quá lỏng/không đáng tin (1 cụm
2.475 ảnh xuyên 10 lớp là dấu hiệu rõ của false-positive hàng loạt, không
phải near-duplicate thật), nên không thể dùng làm ràng buộc split (khớp
quyết định đã có ngày 2026-06-22 "Near-duplicate KHÔNG được dùng để gộp
nhóm khi chia split" — quyết định đó vẫn đúng, nhưng cần làm rõ thêm:
ngay cả việc *báo cáo chẩn đoán* hiện tại cũng không đáng tin với cấu hình
aHash transitive này). Lỗi C có thể khiến dataset thiếu ảnh nếu Kaggle
slug này có nhiều partition. Lỗi D có thể làm sai số liệu đánh giá do đếm
trùng nội dung giống nhau.

**Ảnh hưởng:**
* `train_manifest.csv`, `val_manifest.csv`, `test_manifest.csv`,
  `class_mapping.json`, `split_summary.json`, `split_validation_report.json`
  sinh ra từ `00_dataset_eda_v2.ipynb` (trong `tomato_eda_artifacts.zip`)
  được đánh dấu **`INVALID_FOR_TRAINING — SOURCE-LINEAGE LEAKAGE`** trong
  [[RESULT_REGISTRY]], `PROJECT_STATUS.md`, `CHANGELOG.md`. KHÔNG dùng các
  file này cho Notebook 01–05.
* Không có manifest hợp lệ nào cho đến khi người dùng chạy
  `00_dataset_eda_v3.ipynb` thật trên Colab và Claude kiểm tra lại artifact
  mới.
* Không tiếp tục Giai đoạn 3B (Notebook 01–05) trong lượt làm việc này.
* `src/data_utils.py` sẽ được mở rộng (không xóa hàm cũ một cách phá vỡ
  tương thích nếu tránh được) để thêm: kiểm kê toàn bộ tree
  (partition-aware), `source_group_id`, exact-dedup representative
  selection, split theo `source_group_id` thay cho
  `exact_duplicate_group`, near-duplicate cùng lớp không transitive. Mọi
  thay đổi logic sẽ được nhúng lại vào notebook v3 qua
  `build_notebook_v3.py` (không hand-edit JSON), theo đúng quyết định ngày
  2026-06-21 "Nhúng `src/` vào notebook qua `%%writefile`".

---

## 2026-06-23 — Hoàn tất `00_dataset_eda_v3.ipynb` + `COLAB_RUN_GUIDE_v3.md`; phương pháp kiểm tra local bằng dataset tổng hợp

**Quyết định:** Hoàn tất việc khắc phục 4 lỗi (A/B/C/D) đã xác nhận trong
mục audit ngày 2026-06-22. `notebooks/00_dataset_eda_v3.ipynb` được sinh
bằng script nội bộ `build_notebook_v3.py` (không hand-edit JSON, theo
đúng tiền lệ `build_notebook.py`/`build_notebook_v2.py`), gồm 61 cell (27
markdown + 34 code). Mọi cell `%%writefile eda_src/<module>.py` chứa nội
dung đọc trực tiếp từ `src/<module>.py` tại thời điểm sinh notebook (loại
bỏ rủi ro chép tay sai) — đã xác minh byte-identical (trừ newline cuối)
với `src/reproducibility.py`, `src/data_utils.py`,
`src/visualization_utils.py` hiện tại.

Vì master prompt cấm tuyệt đối tải dataset Kaggle thật hoặc huấn luyện
trong bước "kiểm tra local", nhưng yêu cầu kiểm tra phải đủ mạnh để tin
được logic mới, đã áp dụng phương pháp: dựng một **dataset tổng hợp
(synthetic)** nhỏ, xác định trước (3 lớp × 21 ảnh/lớp = 63 ảnh, gồm cả
biến thể augmentation-UUID giả, 1 exact-duplicate, 1 near-duplicate cùng
lớp, 1 ảnh hỏng/lỗi mỗi lớp), rồi **chạy thật từng cell của chính notebook
đã sinh ra** (qua `nbformat.read` + `exec()` tuần tự trong một namespace
chung, bỏ qua các cell chỉ có ý nghĩa trên Colab: pip install, xác thực
Kaggle, mount Drive, `%%writefile`) trên dataset tổng hợp này — không
phải viết lại logic riêng để "giả lập kết quả".

Sau khi chạy xong, viết assertion trực tiếp trên artifact CSV/JSON sinh
ra (không chỉ kiểm tra "chạy không lỗi"): xác nhận không `source_group_id`
nào trùng giữa train/val/test (chứng minh Lỗi A đã sửa trong logic mới —
KHÔNG chứng minh gì về dataset Kaggle thật, vì đó là dataset giả lập);
không cặp `near_duplicate_candidates_v3.csv` nào có `class_name_a !=
class_name_b` (Lỗi B); không `image_id` nào có `selected_for_split=False`
xuất hiện trong bất kỳ manifest nào (Lỗi D); `dataset_tree_summary.json`
ghi đúng số lớp kỳ vọng (hỗ trợ xác nhận hướng sửa Lỗi C).

**Lý do:** Đây là cách kiểm tra mạnh nhất có thể thực hiện trong giới hạn
"không tải dataset thật, không huấn luyện" của Mục 11 yêu cầu remediation
— chạy đúng code thật (không phải bản tóm tắt/diễn giải lại) và xác minh
bằng số liệu cụ thể, nhất quán với nguyên tắc chống bịa đặt
(anti-fabrication) của dự án. Việc này CHỨNG MINH logic mới tự nhất quán
và đúng theo 4 tiêu chí audit trên dữ liệu giả lập — KHÔNG thay thế cho
việc chạy thật trên Colab với dataset Kaggle thật, vẫn là bước bắt buộc
tiếp theo trước khi có manifest hợp lệ.

**Ảnh hưởng:** `documentation/COLAB_RUN_GUIDE_v3.md` được tạo (không sửa
`COLAB_RUN_GUIDE_v2.md`/`COLAB_RUN_GUIDE.md`), liệt kê đúng 6 file gốc +
25 file `eda_artifacts/` (= 31 file artifact tổng cộng cho v3, so với 20
ở v2) làm checklist xác minh sau khi chạy thật. `PROJECT_STATUS.md` và
`CHANGELOG.md` (2026-06-23) đã cập nhật để phản ánh trạng thái này. Vẫn
**chưa có manifest hợp lệ** cho đến khi người dùng chạy
`00_dataset_eda_v3.ipynb` thật trên Colab với dataset Kaggle thật và
Claude kiểm tra lại artifact thật sinh ra — không tiếp tục Giai đoạn 3B
trong lượt này.

---

## 2026-06-24 — Bugfix v3.1: sửa Lỗi E (ghi đè artifact v2) và Lỗi F (run_log.txt không phản ánh đúng trạng thái hoàn tất)

**Quyết định:** Người dùng tự kiểm tra độc lập trực tiếp trên mã nguồn
`00_dataset_eda_v3.ipynb` (KHÔNG chạy trên Colab) và phát hiện 2 lỗi triển
khai mới, độc lập với 4 lỗi A/B/C/D đã sửa ở v3:

* **Lỗi E** — v3 vẫn ghi artifact vào đúng `colab_artifacts/manifests/`,
  CÙNG đường dẫn mà `00_dataset_eda_v2.ipynb` đã dùng để tạo
  `tomato_eda_artifacts.zip` (artifact thật, đã bị audit độc lập kết luận
  `INVALID_FOR_TRAINING`, đang giữ read-only làm bằng chứng). Nếu chạy v3
  trên cùng Drive đã dùng cho v2, có nguy cơ ghi đè bằng chứng audit.
* **Lỗi F** — `run_log.txt` của v3 được ghi (kèm dòng `STATUS=COMPLETED`)
  TRƯỚC khi tính checksum và tạo ZIP, và không được cập nhật lại sau đó —
  nên dòng `STATUS=COMPLETED` không thực sự xác nhận toàn bộ pipeline (gồm
  checksum + ZIP) đã thành công; nếu hai bước đó thất bại sau khi ghi log,
  `run_log.txt` vẫn nói sai là đã hoàn tất.

Đã tạo `notebooks/00_dataset_eda_v3_1.ipynb` (64 cell, sinh bằng script nội
bộ `build_notebook_v3_1.py` — patch surgical trên `00_dataset_eda_v3.ipynb`,
chỉ thay cell 0 (mô tả), cell 11 (đường dẫn artifact + `run_metadata.json`),
và khối cell 54-60 cũ (7 cell) bằng khối mới 54-63 (10 cell); toàn bộ 53 cell
còn lại — gồm 3 cell `%%writefile` nhúng `src/*.py` — byte-identical với v3,
đã xác minh bằng diff trực tiếp) và `documentation/COLAB_RUN_GUIDE_v3_1.md`,
không sửa `00_dataset_eda.ipynb` (v1), `00_dataset_eda_v2.ipynb`, hay
`00_dataset_eda_v3.ipynb` (đã xác nhận lại SHA256 cả 3 file không đổi sau
khi tạo v3.1).

Sửa cụ thể:

* **Lỗi E**: thêm `RUN_ID = f"v3_1_{<timestamp UTC, giây>}"` và
  `RUN_ROOT = PROJECT_ROOT / "colab_artifacts" / "eda_runs" / RUN_ID`, thay
  cho `colab_artifacts/manifests` cố định. Có assertion tường minh trong
  notebook xác nhận `MANIFEST_DIR` mới khác đường dẫn cũ của v2/v3. Thêm cơ
  chế phòng thủ chống chạy đè lên một lần chạy đã `status="completed"` nếu
  trùng `RUN_ID` (cực hiếm, chỉ khi hai lần "Run all" trùng giây UTC).
* **Lỗi F**: tách lại thứ tự ghi thành 7 bước an toàn — (1) ghi `run_log.txt`
  bản nháp (Bước 16); (2) tính checksum, loại trừ `run_log.txt`/
  `run_metadata.json`/`artifact_checksums.json` (Bước 17); (3) tạo ZIP nháp
  (Bước 18); (4) hoàn thiện `run_log.txt` thật với dòng cuối
  `STATUS=COMPLETED`; (5) cập nhật `run_metadata.json` → `status="completed"`
  + `completed_at_utc`; (6) dựng lại ZIP CUỐI (đã chứa bản hoàn thiện); (7)
  mở lại ZIP cuối bằng `zipfile`, gọi `testzip()` + đối chiếu đủ thành phần
  trước khi coi là xong (Bước 18.1) — nếu bước (7) thất bại,
  `run_metadata.json` được ghi `status="failed"` + `error`, không tự sửa
  rồi tiếp tục. Cell cuối cùng (Bước 19) đổi từ tuyên bố Markdown (ở v3)
  thành **cell CODE** đọc lại `run_metadata.json`/`run_log.txt`/
  `source_group_split_validation.json` từ đĩa (không dùng biến trong bộ nhớ)
  và chỉ in `"EDA V3.1 COMPLETED SUCCESSFULLY"` nếu tất cả đúng, nếu không
  `raise RuntimeError`.

**Deviation tự đề xuất (ngoài yêu cầu gốc của người dùng)**: `artifact_checksums.json`
loại trừ 3 file (`run_log.txt`, `run_metadata.json`, `artifact_checksums.json`
tự tham chiếu) — người dùng chỉ nêu ví dụ loại trừ `run_log.txt`. Claude tự
mở rộng thêm loại trừ `run_metadata.json` vì file này cũng đổi nội dung
(`status`, `completed_at_utc`) SAU bước tính checksum (Bước 17) — nếu tính
checksum cho nó trước, checksum đó sẽ ngay lập tức sai khi `run_metadata.json`
được cập nhật ở Bước 18.1, gây hiểu lầm "tampering" giả. `artifact_checksums.json`
cũng được đổi cấu trúc thành `{"schema_version": "v3_1", "excluded_files":
{...lý do...}, "checksums": {...}}` (so với dict phẳng cũ ở v2/v3) để ghi rõ
LÝ DO loại trừ từng file, tránh người đọc artifact hiểu nhầm là thiếu sót.

Kiểm tra local: dựng dataset tổng hợp mới (3 lớp `ClassA/ClassB/ClassC` × 19
ảnh/lớp = 57 ảnh: 12 ảnh nguồn riêng biệt, 4 biến thể augmentation-UUID giả
cho 2 trong số đó, 1 exact-duplicate byte-for-byte, 1 near-duplicate cùng lớp
(nhiễu vài pixel), 1 ảnh hỏng/lớp), rồi chạy thật toàn bộ cell non-Colab-only
của chính `00_dataset_eda_v3_1.ipynb` (qua `nbformat.read` + `exec()` tuần tự
trong một namespace chung, override duy nhất cell cấu hình để đặt
`USE_GOOGLE_DRIVE=False`/`LOCAL_PROJECT_ROOT` trỏ vào thư mục tạm, bỏ qua
đúng 1 cell `!pip install`; cell mount Drive và cell tải Kaggle tự rơi vào
nhánh không-Colab nhờ `USE_GOOGLE_DRIVE=False` và dataset đã có sẵn — không
cần sửa/bỏ qua thêm). Toàn bộ pipeline chạy hết, cell cuối in đúng
`EDA V3.1 COMPLETED SUCCESSFULLY`. Sau đó viết assertion độc lập trực tiếp
trên artifact sinh ra (không chỉ tin "chạy không lỗi" và không tin lời tự
xác nhận của notebook): xác nhận `MANIFEST_DIR` khác đường dẫn v2/v3 cũ;
`run_metadata.json` đúng vòng đời `running`→`completed` với `completed_at_utc`
hợp lệ; `run_log.txt` dòng cuối là `STATUS=COMPLETED` và các marker
`CHECKSUM_GENERATION_COMPLETED`/`ZIP_CREATION_COMPLETED` xuất hiện TRƯỚC
`STATUS=COMPLETED` trong log; `artifact_checksums.json` đúng
`schema_version="v3_1"`, đúng 3 file bị loại trừ, không tính checksum nhầm
cho `run_log.txt`/`run_metadata.json`; ZIP cuối mở lại bằng `zipfile` không
lỗi (`testzip()` trả `None`) và chứa đủ 31/31 file yêu cầu;
`source_group_split_validation.json` vẫn `status="PASS"` (xác nhận Lỗi A
không bị ảnh hưởng bởi thay đổi v3.1). Kiểm tra riêng cơ chế phòng thủ
chống ghi đè lần chạy đã hoàn tất bằng test cách ly (tạo sẵn
`run_metadata.json` giả với `status="completed"` tại một `RUN_ROOT` rồi xác
nhận đoạn code guard `raise RuntimeError` đúng như thiết kế). Đồng thời chạy
lại `nbformat.validate()`, `ast.parse` từng cell, kiểm tra không cell nào
(ngoài cell 11) còn chứa chuỗi đường dẫn cứng `colab_artifacts/manifests`,
không cell nào còn output/`execution_count` cũ, cell cuối cùng là CODE (không
phải Markdown), và SHA256 của v1/v2/v3 không đổi.

**Lý do:** Hai lỗi này là lỗi triển khai (ghi file), không phải lỗi thuật
toán EDA — tách biệt rõ với 4 lỗi A/B/C/D đã sửa ở v3 (không liên quan đến
tính đúng của source-lineage/near-duplicate/split). Cách sửa run-versioning
(`RUN_ID`/`RUN_ROOT`) và thứ tự ghi an toàn (hoàn thiện log/metadata SAU khi
mọi bước phụ thuộc đã xong, ZIP cuối được mở lại kiểm tra) là kỹ thuật
chuẩn để tránh trạng thái "nói đã xong nhưng chưa thực sự xong" — đúng tinh
thần chống bịa đặt (anti-fabrication) áp dụng cho cả việc TỰ notebook tuyên
bố trạng thái của chính nó, không chỉ áp dụng cho số liệu thực nghiệm model.

**Ảnh hưởng:** `documentation/COLAB_RUN_GUIDE_v3_1.md` được tạo (không sửa
`COLAB_RUN_GUIDE.md`/`_v2`/`_v3`), mô tả đường dẫn artifact mới
`colab_artifacts/eda_runs/<RUN_ID>/` (thay cho `colab_artifacts/manifests/`
cố định) và artifact mới `run_metadata.json`. `PROJECT_STATUS.md`,
`CHANGELOG.md`, `00_governance/RESULT_REGISTRY.md` (2026-06-24) đã cập nhật
để phản ánh trạng thái này. Vẫn **chưa có manifest hợp lệ** cho đến khi
người dùng chạy `00_dataset_eda_v3_1.ipynb` thật trên Colab với dataset
Kaggle thật và Claude kiểm tra lại artifact thật sinh ra — không tiếp tục
Giai đoạn 3B trong lượt này.

Giai đoạn 3B trong lượt này.

---

## 2026-06-26 — Cursor handoff: kiểm toán độc lập + vá nhỏ V3.1

**Quyết định:** Cursor đọc lại workspace thật (không sửa V1/V2/V3), tạo
`00_governance/CURSOR_HANDOFF_AUDIT.md`, xác nhận V3.1 đã tồn tại từ
2026-06-24, rồi vá tối thiểu V3.1 để khớp handoff spec còn thiếu: `ZIP_PATH`
tại `colab_artifacts/eda_runs/tomato_eda_artifacts_{RUN_ID}.zip` (không trong
`<RUN_ID>/`), `zip_path` trong `run_metadata.json`, assert
`LEGACY_V2_MANIFEST_DIR`, copy `run_metadata.json` vào ZIP cuối, in
`ZIP_SHA256`, kiểm tra `split_validation_report` và danh sách file bắt buộc
trong ZIP ở cell cuối.

**Lý do:** Handoff yêu cầu kiểm toán độc lập trước khi tin các tuyên bố
hoàn tất trước đây. Audit xác nhận lỗi E/F của V3 là thật; V3.1 đã khắc
phục phần lớn nhưng còn lệch nhỏ so với spec ZIP/metadata.

**Ảnh hưởng:** `documentation/COLAB_RUN_GUIDE_v3_1.md` cập nhật đường dẫn ZIP.
Trạng thái giữ nguyên: **chưa có manifest hợp lệ** — chỉ
`READY_FOR_COLAB_VALIDATION`. Không tiếp tục Giai đoạn 3B.

---

## 2026-06-26 — Phase 3B.0: class weighting = NONE (primary experiment)

**Quyết định:** Primary experiment dùng **KHÔNG có class weighting**.

**Lý do:**
- Tỉ lệ mất cân bằng rất nhẹ: min 692 / max 770 ≈ 1.11× (Tomato_mosaic_virus nhỏ nhất).
- Class weighting từ image counts không phản ánh đúng source-group imbalance.
- Thêm class weighting mà không preregister riêng sẽ tạo thiên lệch ẩn.

**Ảnh hưởng:** Notebook 01–03 không có weighted loss. Thí nghiệm weighted sensitivity
(nếu muốn) phải được preregister riêng trong một mục mới của DECISION_LOG.md trước khi chạy.
Ghi lại trong `00_governance/TRAINING_PROTOCOL_v1.md` §5.

---

## 2026-06-26 — Phase 3B.0: augmentation policy (canonical)

**Quyết định:** Áp dụng đồng nhất cho cả 3 model:
horizontal flip, rotation ±10°, translation ±5%, zoom ±10%, contrast ±10%.
Online only, chỉ trên training data.

**Lý do:** Augmentation moderate phù hợp với ảnh lá cây (không có vertical flip vì cây không mọc ngược).
Áp dụng đồng nhất để so sánh model công bằng.

**Ảnh hưởng:** Ghi lại trong `00_governance/TRAINING_PROTOCOL_v1.md` §6 và `src/data_pipeline.py:build_augmentation_layer()`.

---

## 2026-06-26 — Phase 3B.0: early stopping patience = 10 epochs

**Quyết định:** Early stopping patience = **10 epochs** cho cả 3 model.
ReduceLROnPlateau patience = 5 epochs, factor = 0.5.

**Lý do:** Patience 10 đủ để tránh dừng quá sớm ở transfer learning khi val_loss
có thể plateau ngắn sau fine-tuning. Cố định trước khi xem kết quả test.

**Ảnh hưởng:** Ghi trong `00_governance/TRAINING_PROTOCOL_v1.md` §8.

---

## 2026-06-26 — Phase 3B.0: two-level evaluation mandatory

**Quyết định:** Bắt buộc dùng **cả hai** cấp đánh giá: image-level và source-group-level.
Source-group aggregation: **mean predicted probability** (không dùng majority vote).

**Lý do:** Audit độc lập yêu cầu. Tomato_mosaic_virus có nhiều biến thể tương quan
trong cùng source group — image-level metrics sẽ inflate accuracy cho lớp này.

**Ảnh hưởng:** `src/evaluation_utils.py:aggregate_source_group_predictions()`,
`00_governance/EVALUATION_PROTOCOL_v1.md`.

---

## (placeholder) — Quyết định về class weighting / augmentation policy

**Trạng thái:** Chưa quyết định. Sẽ ghi cụ thể trong `00_dataset_eda.ipynb`
sau khi phân tích phân bố lớp thật từ dataset Kaggle, theo Mục 10 của master
prompt (yêu cầu phân tích mất cân bằng lớp trước khi quyết định dùng class
weights).

---

## 2026-06-26 — Phase 3B.2: Smoke evaluation + two-stage config fix

**Quyết định:** Sửa ba lỗi smoke audit (Issues A/B/C) trong shared modules và tạo
notebooks `*_v1_2.ipynb`. Bundle smoke `phase3b_smoke_artifacts_20260626T154137Z.zip`
(SHA256 `91a2a66b…`) đăng ký là `TECHNICAL_SMOKE_PASS_WITH_FIXES_REQUIRED` —
**NOT_FOR_REPORTING**. Không chạy full training cho đến khi v1.2 smoke PASS cả 3 model.

**Issue A:** `_compute_sg_metrics` hardcode `num_test_images=1629` → dùng
`len(predictions)` thực tế.

**Issue B:** Smoke test subset chọn theo ảnh lẻ → chuyển sang chọn
`source_group_id`, include toàn bộ ảnh trong group, bắt buộc ≥1 multi-image group
(ưu tiên mosaic virus). Thêm `verify_source_group_probability_aggregation()`.

**Issue C:** Transfer smoke fine-tune hardcode `epochs=20` → `build_training_config()`
với `stage1_epochs_max` / `finetune_epochs_max` (smoke: 2/2; full: 30/30 per protocol).

**Ảnh hưởng:** `src/data_pipeline.py`, `src/evaluation_utils.py`,
`src/training_utils.py`, `src/model_builders.py`; notebooks v1_2;
`COLAB_TRAINING_GUIDE_v1_2.md`; `scripts/validate_phase_3b2_smoke_patch.py` (30/30 PASS).

---

## 2026-06-26 — Phase 3B.1: Environment API mismatch (Custom CNN smoke failure)

**Quyết định:** Chuẩn hóa `capture_environment` về **một API duy nhất** trong
`src/reproducibility.py`. `src/training_utils` chỉ re-export, không giữ implementation
legacy. Notebooks Colab dùng bản `*_v1_1.ipynb` với kiểm tra signature sớm trước
khi training.

**Nguyên nhân gốc:** Notebooks v1 import `capture_environment` từ
`src.training_utils` (signature `()`), nhưng training loop gọi với
`dataset_slug`, `dataset_download_method`, `split_seed` — API của
`src.reproducibility`. Colab load đúng module được import → TypeError sau khi
training/evaluation đã chạy xong.

**Run lỗi (giữ nguyên artifact, không báo cáo):**
`custom_cnn_smoke_seed42_20260626T144907Z` — `FAILED_SMOKE_ENVIRONMENT_EXPORT`,
`INCOMPLETE_SMOKE_RUN`, `NOT_FOR_REPORTING`.

**Ảnh hưởng:** Tạo `01_custom_cnn_v1_1.ipynb`, `02_mobilenetv2_v1_1.ipynb`,
`03_efficientnetb0_v1_1.ipynb`; `COLAB_TRAINING_GUIDE_v1_1.md`;
`scripts/validate_phase_3b1_environment_api.py`. Notebooks v1 giữ nguyên làm
bằng chứng lịch sử.

---

## 2026-06-26 — Phase 3B.3: Pre-full protocol and parameter accounting patch

**Quyết định:** Giữ `early_stopping_patience=10` theo `TRAINING_PROTOCOL_v1.md` §8 (không sửa protocol
để khớp code cũ ghi 15). Bổ sung accounting tham số theo stage và chọn checkpoint toàn cục
(`min val_loss` trên cả stage 1 và fine-tune). Tạo notebooks `*_v1_3.ipynb`.

**Audit bundle:** `phase3b_smoke_v1_2_artifacts_20260626T163910Z.zip`
(SHA256 `6a6f32a7…`) — Issues A–C PASS; FULL TRAINING HOLD cho Issues D–E.

**Issue D:** Smoke configs ghi `early_stopping_patience=15` → notebooks + `build_training_config`
dùng 10; guard `REGISTERED_EARLY_STOPPING_PATIENCE`.

**Issue E:** `parameter_count.json` chỉ báo ~12,810 trainable (frozen stage 1) → schema
stage-specific + `model_summary_stage1.txt` / `model_summary_finetune.txt`.

**Checkpoint:** `StageCheckpointManager` — per-stage dirs, `checkpoint_selection.json`,
global `best_checkpoint/` không bị fine-tune xấu hơn ghi đè stage 1 tốt hơn.

**Ảnh hưởng:** `src/training_utils.py`, `src/model_builders.py`, `src/artifact_utils.py`;
notebooks v1_3; `COLAB_TRAINING_GUIDE_v1_3.md`;
`scripts/validate_phase_3b3_pre_full_patch.py`; clarification §8/§11 trong
`TRAINING_PROTOCOL_v1.md` (checkpoint policy, không đổi patience).

**Trạng thái:** `READY_FOR SHORT TRANSFER SMOKE VERIFICATION` — full training NOT STARTED.

---

---

## 2026-07-10 — Phase CV-1: Computer Vision scope freeze & governance reconciliation

**Quyết định:** Khóa phạm vi khoa học giữa kỳ (Custom CNN) và cuối kỳ (Transfer
Learning + so sánh) trong một project duy nhất. Tạo `CV_PROJECT_SCOPE.md` làm
tài liệu scope freeze. Không duplicate dataset/manifests/training logic. Không
dùng V2 invalid manifests hoặc smoke artifacts cho báo cáo khoa học.

**Protocol vs implementation (TL head):** `DOCUMENTATION_DRIFT — NOT A SCIENTIFIC
BLOCKER`. `TRAINING_PROTOCOL_v1.md` §11 mô tả `GAP → Dense(256) → Dropout → Dense`;
implementation thực tế: `GAP → Dropout(0.4) → Dense`. Smoke v1.3 đã train với
implementation hiện tại. Amendment: `PROTOCOL_IMPLEMENTATION_RECONCILIATION_CV1.md`.
Custom CNN (giữa kỳ) không drift. TL drift chỉ ảnh hưởng cuối kỳ — cần user
xác nhận trước full TL runs (không blocker cho CV-2 Custom CNN gate).

**Artifact schema:** `ARTIFACT_SCHEMA_v1_3.md` là canonical cho notebooks `*_v1_3`.
`ARTIFACT_SCHEMA.md` giữ làm historical reference. Aggregation layer (`seed_results.csv`,
`summary_results.json`) planned — chưa implement Notebook 04.

**Smoke v1.3 evidence (filesystem audit 2026-07-10):** Bundle verified;
9/9 runs PASS; `READY_FOR_FULL_TRAINING` (technical only). Record:
`SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md`.

**Ảnh hưởng:** `PROJECT_STATUS.md` (CV track granular statuses), `RESULT_REGISTRY.md`
(classification rules), không sửa code/model/hyperparams/manifests/splits.

**Trạng thái:** Phase CV-1 COMPLETE. Next: CV-2 Custom CNN Pre-Full Readiness Gate
(plan in `CV_PROJECT_SCOPE.md` §6) — chờ user approval.

---

## 2026-07-10 — Phase CV-3A: SEEDS_TO_RUN execution override (EXECUTION_CONTROL_ONLY)

**Quyết định:** Thêm cơ chế `SEEDS_TO_RUN` vào `notebooks/01_custom_cnn_v1_3.ipynb`
để chạy một seed mỗi phiên Colab, bắt đầu với C01 (`SEEDS_TO_RUN = [42]`).
Danh sách seed chính thức `SEEDS = [42, 123, 2026]` **không đổi**. Validation cứng:
`set(SEEDS_TO_RUN) ⊆ set(SEEDS)` và không rỗng.

**Phân loại:** `EXECUTION_CONTROL_ONLY` — không thay đổi dataset, manifests, split,
augmentation, kiến trúc, optimizer, learning rate, epoch limits, early stopping,
checkpoint selection, evaluation protocol, artifact schema.

**Lý do:** CV-2 `CONDITIONAL_GO` khuyến nghị 1 seed/session để giảm rủi ro timeout/OOM
trên Colab; C01 là run full-mode đầu tiên cần isolation seed 42.

**Ảnh hưởng:** Cell 9 loop `for seed in SEEDS_TO_RUN`. C02/C03: operator đổi
`SEEDS_TO_RUN` sau khi run trước validated. Notebooks 02/03 chưa patch (ngoài phạm vi CV-3A).

**Trạng thái:** CV-3A COMPLETE. C01 launch: `C01_READY_WITH_OPERATOR_CHECKS`.
Không training từ Cursor. Không đăng ký RESULT_REGISTRY cho đến post-run validation.

---

## 2026-07-11 — Phase CV-3C: Kaggle portability + execution-control unification + preflight

**Quyết định:** Triển khai lớp cấu hình nền tảng (`src/platform_config.py`) và thống nhất
`SEEDS_TO_RUN` trên cả ba notebook v1_3; tạo gói preflight Kaggle (`00_kaggle_preflight_cv3c.ipynb`)
không chạy full-mode training.

**Phân loại:**
- `EXECUTION_CONTROL_ONLY` — `SEEDS_TO_RUN` trên NB02/03, validation duplicate/empty/subset
- `PATH_PORTABILITY_ONLY` — Cells 4–5 platform-aware; Colab mount có điều kiện
- `PREFLIGHT_DIAGNOSTIC_ONLY` — K0–K4 + K3 preprocessing diagnostic

**Không thay đổi:** manifests, split, augmentation, architecture, optimizer, LR, epochs,
patience, checkpoint policy, evaluation metrics, preprocessing code.

**Ảnh hưởng:** NB01–03 dùng `configure_paths()`; campaign `SEEDS=[42,123,2026]` giữ nguyên;
operator chạy preflight trước Kaggle pilot; C01 Colab runbook vẫn hợp lệ (`RUNBOOK_SUPPLEMENT`).

**Trạng thái:** `CV3C_COMPLETE_WITH_PREFLIGHT_PENDING`. K0–K4 runtime PASS chưa có —
chờ operator trên Kaggle. Không training. Không kết quả khoa học.

---

## (placeholder) — Quyết định chọn model checkpoint cuối cùng cho inference demo

**Trạng thái:** Chưa quyết định. Chỉ thực hiện sau khi `04_model_comparison.ipynb`
có kết quả thật từ ít nhất 3 seed cho mỗi mô hình (xem STOP CONDITION ở
Giai đoạn 4).
