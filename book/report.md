# Báo cáo Tổng hợp: Phân tích So sánh & Thảo luận

Sau bốn chương thực nghiệm chi tiết trên hai dạng dữ liệu hoàn toàn khác biệt, chương tổng kết này đặt toàn bộ bằng chứng định lượng của **Phần A (Dữ liệu Dạng Bảng)** và **Phần B (Dữ liệu Văn bản)** lên cùng một mặt bằng đối chiếu. Thay vì nhìn từng kỹ thuật tiền xử lý như những thao tác rời rạc, chúng ta xâu chuỗi mối liên hệ giữa chẩn đoán EDA, thiết kế pipeline, các đánh đổi kỹ thuật (*engineering trade-offs*) và những nguyên lý cốt lõi có thể mang theo vào bất kỳ bài toán Khoa học Dữ liệu nào.

---

## 1. Tổng hợp Phần A — Dữ liệu Dạng Bảng (`previous_application.csv`)

Trong dữ liệu tín dụng thực tế, thách thức không chỉ nằm ở quy mô hơn một triệu bản ghi mà còn ở cấu trúc nhiễu ẩn sâu trong quy trình nghiệp vụ. Phần tổng hợp dưới đây nối liền mạch từ bức tranh chẩn đoán EDA ở `01_EDA_tabular.ipynb` sang toàn bộ các quyết định định lượng trong pipeline tiền xử lý `02_preprocessing_tabular.ipynb`.

### 1.1. Từ khám phá dữ liệu đến định nghĩa bài toán (`01_EDA_tabular.ipynb`)

Quá trình khám phá trên tập gốc **`1,670,214` bản ghi × `37` cột** (`0` dòng trùng lặp) kết hợp thống kê toàn tập với **lấy mẫu phân tầng cố định** theo `NAME_CONTRACT_STATUS` (`20,000–50,000` dòng cho `Histogram/KDE`, `missingno`, `Little's MCAR Test` và `Boxplot`) đã phơi bày ba đặc tính cấu trúc quan trọng. Thứ nhất, hai trạng thái `Canceled` (`18.94%`) và `Unused offer` (`1.58%`) thiếu các cột tài chính cốt lõi trên **`96%`** và không phản ánh quyết định thẩm định rủi ro; nhờ đó bài toán được chốt rõ ở dạng phân loại nhị phân **`Approved` (`TARGET = 0`, `78.10%`, `1,036,781` dòng) vs `Refused` (`TARGET = 1`, `21.90%`, `290,678` dòng)** trên **`1,327,459` bản ghi × `38` cột**.

Thứ hai, kiểm định **D'Agostino-Pearson** bác bỏ tính chuẩn trên toàn bộ **`19 / 19` biến số** ($p < 0.05$): các biến tiền tệ lệch phải rất mạnh, `AMT_DOWN_PAYMENT` lộ diện lỗi âm (`min = -0.9`), `SELLERPLACE_AREA == -1` chiếm tới **`45.66%`** (`762,675` dòng), còn nhóm cột `DAYS_*` chứa hằng số placeholder **`365243.0`** đẩy tỉ lệ thiếu thực tế của `DAYS_FIRST_DRAWING` lên **`96.25%`**. Thứ ba, ma trận tương quan phát hiện **`4` cặp Pearson $|r| > 0.9$** (`AMT_APPLICATION`–`AMT_GOODS_PRICE`: `0.9999`) và **`9` cặp Spearman $|\rho| > 0.9$**, trong khi **Little's MCAR Test** ($\chi^2 = 31340.55$, $\text{df} = 79$, $p < 0.05$) kết hợp bảng chéo khẳng định cơ chế thiếu **MAR**: cụm 6 cột hậu giải ngân thiếu **`100.00%`** ở nhóm `Refused` (nguồn *Target Leakage* buộc phải loại bỏ cùng `CODE_REJECT_REASON`), còn `AMT_DOWN_PAYMENT` thiếu `93.59%` ở `Cash loans` so với chỉ `0.70%` ở `Consumer loans`.

### 1.2. Bảng đối chiếu định lượng Tiền xử lý Dạng Bảng (`02_preprocessing_tabular.ipynb`)

| Hạng mục | Phương pháp so sánh | Chỉ số định lượng chính | Kết luận & Lựa chọn |
| :--- | :--- | :--- | :--- |
| **Làm sạch & Tách tập** | Xóa 12 cột rò rỉ/ID/thiếu $>99\%$; chuyển `365243.0`, `-1`, `<0` về `NaN`; tách cờ `0/1` | Toàn tập: `1,061,967` train / `265,492` test (`25` đặc trưng); Batch đối chứng: `24,000` / `6,000` | Khóa ranh giới `Train / Test` toàn cục trước khi rút batch đối chứng; tách riêng `NFLAG_LAST_APPL_IN_DAY` khỏi `10` biến số liên tục. |
| **Điền khuyết (10% MCAR)** | Mean, Median, Mode, k-NN ($k=3,5,10$), MICE | **`k-NN (k=10)`**: **RMSE = `0.12105`** (`MAE = 0.06172`); `MICE`: `0.12475`; `Mean`: `0.15051`; `Median`: `0.15779` (`MAE = 0.09169`); `Mode`: `0.18594` | Đa biến giảm ~`20%` RMSE nhờ tương quan cụm `AMT_*`. Pipeline chính chọn `Median` + `most_frequent` để đạt $O(n)$ và ổn định trên cột thiếu $>35\%$. |
| **Phát hiện ngoại lai** | IQR, Z-score, IForest, LOF, DBSCAN | Tỉ lệ: `IQR` `18.35%`, `Z-score` `9.62%`, `IForest(0.05)` `5.00%`, `LOF` `5.00%`, `DBSCAN` `1.08%`; **KS test**: `AMT_*` `0.0348–0.0365`, `DAYS_DECISION` `0.01135` | `LOF` tách biệt với nhóm toàn cục (Jaccard thấp). Giữ toàn bộ quan sát (khoản vay lớn giàu tín hiệu `Refused`) và nén đuôi bằng chuẩn hóa. |
| **Chuẩn hóa & Levene's test** | Min-Max, Z-score, RobustScaler, Quantile (`uniform`, `normal`) | `Levene's stat` (`AMT_CREDIT`): Raw / Linear = `1183.8009`; **`Quantile (Uniform)`** = **`278.4098`**; `Quantile (Normal)` = `1665.0845` | Phép tuyến tính bất biến affine nên giữ nguyên độ lệch. Chọn **`Quantile (Normal)`** cho `10` biến số liên tục để tạo dạng chuông đối xứng. |
| **Mã hóa & VIF** | One-Hot, Ordinal, Binary+OHE, Frequency, Target Encoding (5-fold OOF) | `OHE`: `108` cột (`max_vif = 5.25e+11`); `Binary+OHE`: `74` cột; **`OOF Target Encoding`**: **`14` cột** (`max_vif = 29.21`, `4` cột $>10$) | **`5-fold OOF Target Encoding`** ($m=10$) chống *target leakage*, nén gọn chiều và kiểm soát đa cộng tuyến vượt trội so với OHE. |
| **Chọn & Giảm chiều** | ANOVA/Chi2/MI, RF/GB/RFECV, PCA, t-SNE | **`RFECV`**: **`17 / 25`**; 5-fold CV `F1-macro`: `0.6820` ($k=10$) $\rightarrow$ `0.6996` ($k=15$) $\rightarrow$ **`0.7056`** ($k=25$); **PCA**: **`5 / 25`** $\ge 90\%$ phương sai | `RF_Rank` vượt trội `MI_Rank` tại $k=10, 15$ nhờ tránh lặp thông tin cụm `AMT_*`. Giữ nguyên `25` đặc trưng để bảo toàn diễn giải nghiệp vụ. |
| **Mất cân bằng lớp** | Baseline, SMOTE, ADASYN, Random Under-sampling *(Test gốc `n=6,000`)* | `Baseline`: P=`0.8339`, R=`0.6788`, F1=`0.7143`, AUC=`0.8382`<br>**`SMOTE`**: P=`0.7005`, **R=`0.7577`**, **F1=`0.7150`**, **AUC=`0.8404`**<br>`ADASYN`: F1=`0.6682`; `Under-sampling`: F1=`0.7087` | **`SMOTE`** tối ưu toàn diện (`Recall` `+7.89%`). `ADASYN` tụt `F1` do khuếch đại nhiễu vùng biên chồng lấp; `Under-sampling` gọn nhẹ cho dữ liệu lớn. |
| **Chunk-based (Mục 8)** | Global Fit trên `X_train_full` + Chunk-wise Transform (`100k`/chunk) | Train: **`1,061,967 × 26`** (`11` chunks, `481.8 MB`)<br>Test: **`265,492 × 26`** (`3` chunks, `120.5 MB`) | Bảo toàn `100%` dữ liệu, đồng nhất thang đo giữa mọi chunk và giữ Peak RAM ổn định. |

### 1.3. Nhận xét & Thảo luận đánh đổi (Phần A)

Bảng tổng hợp trên cho thấy tiền xử lý dữ liệu bảng quy mô lớn thực chất là chuỗi quyết định đánh đổi có tính toán. Đánh đổi đầu tiên nằm giữa **độ chính xác và khả năng mở rộng (*Accuracy–Scalability*)**: dù các thuật toán $O(n^2)$ như `k-NN (k=10)`, `MICE`, `LOF`, `DBSCAN` hay `t-SNE` mang lại bằng chứng định lượng sâu sắc trên batch đối chứng `30,000` dòng, chúng không thể chạy trực tiếp trên `1.32` triệu bản ghi; kiến trúc lai **Batch phân tầng (`30k`) + Global Fit & Chunk-wise Transform $O(n)$ (`100k`/chunk)** đã giải quyết trọn vẹn nút thắt bộ nhớ mà vẫn bảo toàn `100%` dữ liệu sạch đầu ra.

Đánh đổi thứ hai nằm ở trục **Precision–Recall** khi xử lý mất cân bằng lớp: `SMOTE` nâng `Recall macro` lên `0.7577` nhưng kéo `Precision macro` giảm từ `0.8339` xuống `0.7005`, trong khi `ADASYN` tụt `F1-macro` xuống `0.6682` vì khuếch đại nhiễu ở vùng biên chồng lấp. Bởi `AUC-ROC` của cả bốn phương án đều ổn định quanh `0.835–0.840`, việc xuất tập dữ liệu sạch trước bước resampling ở Mục 8 giúp giai đoạn mô hình hóa phía sau linh hoạt áp dụng `SMOTE`, `class_weight="balanced"` hoặc tinh chỉnh ngưỡng quyết định (*threshold tuning*) tùy theo khẩu vị rủi ro tín dụng.

---

## 2. Tổng hợp Phần B — Dữ liệu Văn bản (`IMDB Dataset of 50K Movie Reviews`)

Trái ngược với dữ liệu bảng vốn bị chi phối bởi giá trị khuyết và mất cân bằng lớp, kho bình luận điện ảnh IMDB lại đặt ra bài toán tinh tế hơn nhiều: biến ngôn ngữ tự nhiên giàu nhiễu định dạng web và sắc thái phủ định thành biểu diễn số mà không đánh mất tín hiệu cảm xúc cốt lõi.

### 2.1. Từ khám phá văn bản đến định hướng chuẩn hóa (`03_EDA_text.ipynb`)

Kiểm toán toàn bộ **`50,000`** bài đánh giá phim cho thấy cấu trúc nhãn hoàn hảo (`25,000 positive` / `25,000 negative`, `0` giá trị thiếu, `0` xung đột nhãn trong `418` bài trùng lặp `0.84%`), nhưng lớp văn bản bên trong nhiễm đậm đặc nhiễu web với **`29,202` mẫu (`58.40%`)** chứa thẻ HTML `<br />`, **`4,660` mẫu (`9.32%`)** chứa ký tự ngoài ASCII, `195` URL (`0.39%`) và `11` HTML entities (`0.02%`). Độ dài tài liệu lệch phải mạnh (`positive`: trung bình `232.85`, trung vị `172.0`; `negative`: `229.46`, trung vị `174.0`; `IQR` ghi nhận `3,708` bài hay `7.42%` vượt `511` từ, kéo dài tới `2,470` từ), trong đó kiểm định **Mann-Whitney U** cho thấy `word_len` khác biệt nhẹ ($p = 0.0287 < 0.05$) còn `char_len` không có ý nghĩa thống kê ($p = 0.1733$) — khẳng định độ dài không phải tín hiệu phân loại mạnh nhưng là cảnh báo sớm cho giới hạn `256` token của Transformer.

Sâu hơn ở tầng từ vựng và ngữ nghĩa, chỉ số `TTR` toàn tập đạt **`0.00849`** ($|V| = 99,420$, $N = 11,709,196$, giảm từ `~0.0124` từng lớp theo hiệu ứng bão hòa Heaps) và phân phối tần suất khớp chặt **Định luật Zipf** ($R^2 = 0.9723$, $\alpha = 1.7416$). Kết hợp phân tích hư từ (`49.11%` / `49.99%`), từ loại `POS` (thuần tiếng Anh với mật độ *stopword* `49.69%`), chủ đề ẩn `NMF` và `TruncatedSVD 2D` (`Silhouette = 0.0064`), EDA chỉ ra rằng tín hiệu cảm xúc nằm chủ yếu ở tổ hợp `Bigram` và ngữ cảnh phủ định chứ không nằm ở độ dài hay tần suất đơn từ thô.

### 2.2. Bảng đối chiếu định lượng Tiền xử lý Văn bản (`04_preprocessing_text.ipynb`)

| Hạng mục | Phương pháp so sánh | Chỉ số định lượng chính | Kết luận & Lựa chọn |
| :--- | :--- | :--- | :--- |
| **Chuẩn hóa văn bản** | Lowercase $\rightarrow$ HTML/URL/@/# $\rightarrow$ Ký tự đặc biệt & số $\rightarrow$ Khoảng trắng | Từ vựng giảm `136,699` $\rightarrow$ **`49,958`** (`-63.45%` tổng thể, riêng bước 3 giảm `-57.45%`); `avg_chars`: `1309.00` $\rightarrow$ `1247.89` | Loại bỏ markup & dấu câu dính từ giúp giảm mạnh nhiễu mà vẫn bảo toàn dấu nháy đơn trong từ phủ định (`don't`, `isn't`). |
| **4 chiến lược Tokenization** | Word, Sentence, Character, Subword BPE (`tokenizers`) | `Word`: OOV `1.257%`; `Sentence`: OOV `97.647%`; `Char`: OOV `0%` (dài `1230.04`); **`BPE (7,932)`**: **OOV `0.000%`**, dài `264.02` | **Subword BPE** đạt điểm cân bằng Pareto tối ưu: nén từ điển `-83%` so với Word-level, triệt tiêu OOV và chỉ tăng độ dài `+14.4%`. |
| **Loại bỏ Stop words** | Trước vs Sau lọc stop words (`NLTK`) | Vocab: `46,591` $\rightarrow$ `46,447`; `NB Acc/F1`: `0.8435` $\rightarrow$ **`0.8545`** (`+1.10%`); `mean MI`: `0.000528` $\rightarrow$ `0.000487` | Cải thiện rõ `Naive Bayes`, nhưng `mean MI` giảm nhẹ do danh sách mặc định xóa nhầm từ phủ định (`not`, `no`, `never`). |
| **Stemming & Lemmatization** | Raw, Porter, Snowball, WordNet Lemmatizer | `Raw`: F1=`0.8686`; `Porter`: collision `32.34%` (F1=`0.8668`); `Snowball`: `33.29%` (F1=`0.8659`); **`WordNet`**: **`10.79%`** (F1=**`0.8678`**) | Lemmatization ít gộp nhầm từ khác sắc thái hơn Stemming; trên tập đủ lớn, giữ nguyên biến thể hình thái vẫn bảo toàn tín hiệu tốt nhất. |
| **Vector hóa không gian** | BoW, TF-IDF (`1,2,3-gram`), Word2Vec (`PyTorch 64d`) | `BoW`: sparsity `98.78%`, sil=`0.0077`; `TF-IDF`: sparsity `98.65%`, sil=`0.0029`; **`Word2Vec`**: sparsity **`0%`**, **sil=`0.0170`** | Word2Vec tự cài bằng PyTorch nén chiều >`150×` và đạt Silhouette cao nhất, nhưng bị hiện tượng *mean-pooling collapse* (`cos ~ 0.95`). |
| **Sentence Transformer (`Nâng cao`)** | TF-IDF (`1,2-gram`) vs `all-MiniLM-L6-v2` (`384d`) | `K-Means silhouette`: TF-IDF `0.0087` vs **MiniLM `0.0594`** (`~6.8×`); `LinearSVC F1`: **TF-IDF `0.8530`** vs MiniLM `0.7749` | `MiniLM` vượt trội ở gom cụm ngữ nghĩa, nhưng thua `TF-IDF` (`-7.81%`) ở phân loại review dài do bị cắt chuỗi tại `256` wordpieces. |

### 2.3. Nhận xét & Thảo luận đánh đổi (Phần B)

Các kết quả ở Phần B bác bỏ hai giả định phổ biến trong NLP cơ bản: *xóa nhiều hơn không đồng nghĩa với sạch hơn*, và *mô hình hiện đại hơn không tự động thắng trên mọi tác vụ*. Ở bước chuẩn hóa từ vựng, việc lọc *stop words* mặc định tuy nâng `Naive Bayes` thêm `+1.10%` nhưng làm giảm `mean MI` vì vô tình xóa các từ phủ định (`not`, `no`, `never`); do đó trong phân tích cảm xúc thực tế, cần dùng danh sách *stop words* tùy chỉnh bảo toàn phủ định, đồng thời khử `418` bản ghi trùng lặp trước khi chia `Train / Test` để triệt tiêu nguy cơ rò rỉ dữ liệu.

Tương tự, ở bước biểu diễn nâng cao, `all-MiniLM-L6-v2` vượt trội gấp `~6.8` lần ở gom cụm không giám sát (`0.0594` vs `0.0087`) nhưng lại thua `TF-IDF (1,2-gram)` tới `-7.81%` trên `LinearSVC` (`0.7749` vs `0.8530`). Nguyên nhân nằm ở chính sự giao cắt giữa bản chất dữ liệu và kiến trúc mô hình: bài review IMDB dài trung bình `~230` từ với đuôi vượt `500–1,000` từ nên bị `MiniLM` cắt mất phần kết luận cuối bài tại ngưỡng `256` wordpieces, trong khi mục tiêu tiền huấn luyện theo độ tương đồng chủ đề cũng khác với mục tiêu phân cực cảm xúc.

---

## 3. Đối chiếu Tổng thể giữa Dữ liệu Bảng và Văn bản

Đặt hai phần thực nghiệm cạnh nhau giúp ta vượt qua ranh giới của từng thư viện riêng lẻ để nhìn thấy cấu trúc chung của bài toán tiền xử lý dữ liệu. Dù hình thái dữ liệu, nguồn nhiễu và hình học không gian khác biệt hoàn toàn, cả hai miền đều xoay quanh cùng một trục cốt lõi: nhận diện đúng nguồn nhiễu đặc thù, kiểm soát áp lực chiều/quy mô và giữ kỷ luật chống rò rỉ dữ liệu.

| Khía cạnh | Phần A — Dữ liệu Dạng Bảng (*Tabular*) | Phần B — Dữ liệu Văn bản (*Text*) |
| :--- | :--- | :--- |
| **Nguồn nhiễu đặc trưng** | Placeholder số (`365243.0`, `-1`), giá trị âm lỗi (`-0.9`), thiếu có cấu trúc MAR và biến rò rỉ hậu nghiệm. | Thẻ HTML `<br />` (`58.40%`), ký tự ngoài ASCII (`9.32%`), dấu câu dính từ, hư từ áp đảo và đuôi từ hiếm Zipf ($\alpha = 1.74$). |
| **Thách thức quy mô & chiều** | Số dòng rất lớn (`1.32M` dòng) nhưng số chiều gọn (`25` đặc trưng) $\rightarrow$ dùng **Batch đối chứng + Chunk-based**. | Số dòng vừa (`50k` dòng) nhưng số chiều từ vựng khổng lồ (`~100k` từ thô) $\rightarrow$ dùng **BPE / TF-IDF / Embedding dày**. |
| **Bài toán mất cân bằng** | Mất cân bằng rõ (`78.10%` vs `21.90%`) $\rightarrow$ cần `SMOTE` / `class_weight` / *threshold tuning*. | Cân bằng tuyệt đối (`50%` vs `50%`) $\rightarrow$ tập trung vào chất lượng biểu diễn ngữ nghĩa & cực tính. |
| **Rủi ro Data Leakage chính** | Biến hậu giải ngân (`DAYS_*`, `CODE_REJECT_REASON`), Target Encoding không OOF, resampling trước khi split. | Fit từ điển/`BPE`/`TF-IDF` trên toàn tập trước khi split; văn bản trùng lặp rơi vào cả `Train` và `Test`. |

**Nhận xét:** Bảng đối chiếu cho thấy sự đối xứng thú vị giữa hai dạng dữ liệu: dữ liệu bảng là bài toán **"nhiều dòng, ít cột"** đòi hỏi kỹ nghệ mở rộng bộ nhớ theo *chunk* và xử lý mất cân bằng lớp, còn dữ liệu văn bản là bài toán **"ít dòng hơn, siêu cao chiều"** đòi hỏi nghệ thuật nén từ điển (*BPE*) và lựa chọn không gian biểu diễn phù hợp với độ dài chuỗi. Điểm giao nhau bất biến giữa cả hai thế giới là **Data Leakage** — dù ở dạng cột hậu giải ngân hay từ điển `fit` trước khi tách tập, rò rỉ dữ liệu đều âm thầm thổi phồng điểm đánh giá nếu không bị khóa chặt ngay từ dòng code đầu tiên.

---

## 4. Kết luận & Bài học Thực tiễn

Khép lại toàn bộ đồ án, ba nguyên lý thực hành đọng lại rõ ràng nhất từ hơn một triệu hồ sơ tín dụng và năm mươi nghìn bài bình luận điện ảnh. Thứ nhất, **không tồn tại kỹ thuật tiền xử lý "vạn năng"**: mọi lựa chọn trong pipeline phải bắt nguồn từ bằng chứng thống kê (`D'Agostino-Pearson`, `Little's MCAR`, `KS test`, `Levene`, `VIF`, `Mann-Whitney U`) gắn chặt với ngữ cảnh nghiệp vụ — như giữ lại khoản vay ngoại lai giá trị lớn và biến cờ `0/1` ở Phần A, hay bảo toàn từ phủ định và cảnh giác giới hạn `256` token ở Phần B. Thứ hai, **thiết kế tính toán phải đi đôi với quy mô dữ liệu**: chiến lược lai giữa lấy mẫu phân tầng cố định cho EDA/đối chứng thuật toán $O(n^2)$ và xử lý *chunk-based* (`Global Fit + Chunk-wise Transform`) cho pipeline chính $O(n)$ giúp cân bằng hoàn hảo giữa chiều sâu thực nghiệm, độ ổn định RAM và tính toàn vẹn của `100%` dữ liệu đầu ra. Cuối cùng, **chống rò rỉ dữ liệu là kỷ luật sống còn**: khóa ranh giới `Train / Test` phân tầng trước mọi bước học tham số và luôn đo lường trên tập `Test` gốc chưa tái cân bằng là điều kiện bắt buộc để mọi kết quả định lượng phản ánh trung thực năng lực mô hình ngoài đời thực.

Trong các giai đoạn phát triển tiếp theo, hai bộ dữ liệu sạch từ Phần A và Phần B đã sẵn sàng để mở rộng sang xây dựng mô hình dự báo phi tuyến (*Gradient Boosting / LightGBM* kết hợp *threshold tuning* cho dữ liệu tín dụng; *Long-context Transformer* hoặc *chunked pooling* khắc phục ngưỡng `256` token cho văn bản dài).

---

## 5. Tài liệu & Nguồn dữ liệu Tham khảo

- **Dữ liệu Phần A (Tabular):** [Home Credit Default Risk (`previous_application.csv`) — Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data)
- **Dữ liệu Phần B (Text):** [IMDB Dataset of 50K Movie Reviews — Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup)
- **Mô hình tiền huấn luyện (Phần B):** [Sentence Transformer `all-MiniLM-L6-v2` — Hugging Face](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- **Đề bài gốc:** [Course Lab Book — Data Preprocessing (HCMUS CS)](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)
- **Tham khảo EDA Home Credit:** [Home Credit Complete EDA + Feature Importance — Kaggle (codename007)](https://www.kaggle.com/code/codename007/home-credit-complete-eda-feature-importance#6.-Pearson-Correlation-of-features)
- **Tham khảo Text EDA & Sentiment Analysis (IMDB):** [Sentiment Analysis: Cleaning, EDA, BERT (88% Acc) — Kaggle (madz2000)](https://www.kaggle.com/code/madz2000/sentiment-analysis-cleaning-eda-bert-88-acc#Description-of-Dataset)
