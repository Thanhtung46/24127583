# Báo cáo Tổng hợp: Phân tích So sánh & Thảo luận

Chương này tổng hợp toàn bộ kết quả định lượng từ **Phần A (Dữ liệu Dạng Bảng)** và **Phần B (Dữ liệu Văn bản)**, đối chiếu các nguyên lý xử lý đặc thù giữa hai dạng dữ liệu và đúc kết những đánh đổi kỹ thuật quan trọng.

---

## 1. Tổng hợp Phần A — Dữ liệu Dạng Bảng (`previous_application.csv`)

### 1.1. Tóm tắt phát hiện từ EDA (`01_EDA_tabular.ipynb`)
- **Quy mô & Bài toán mục tiêu:** Từ **`1,670,214` bản ghi × `37` cột** gốc (`0` dòng trùng lặp), hai trạng thái `Canceled` (`18.94%`) và `Unused offer` (`1.58%`) thiếu cột tài chính cốt lõi trên **`96%`** và không phản ánh quyết định thẩm định rủi ro. Bài toán được chốt ở dạng phân loại nhị phân **`Approved` (`TARGET = 0`, `78.10%`, `1,036,781` dòng) vs `Refused` (`TARGET = 1`, `21.90%`, `290,678` dòng)** — tổng **`1,327,459` bản ghi × `38` cột**.
- **Chiến lược lấy mẫu trong EDA:** Thống kê tổng quát, kiểm định chuẩn và tương quan chạy trên toàn tập `1.67M` dòng; trực quan hóa mật độ lớn và kiểm định nặng (`Histogram/KDE`, `missingno`, `Little's MCAR Test`, `Boxplot`) dùng **lấy mẫu phân tầng cố định** theo `NAME_CONTRACT_STATUS` (`20,000–50,000` dòng).
- **Phân phối & Giá trị bất thường:** Kiểm định **D'Agostino-Pearson** bác bỏ tính chuẩn trên **`19 / 19` biến số** ($p < 0.05$). Các biến tiền tệ lệch phải mạnh; nhóm `DAYS_*` chứa placeholder **`365243.0`** (đẩy tỉ lệ thiếu thực tế của `DAYS_FIRST_DRAWING` lên **`96.25%`**); `SELLERPLACE_AREA == -1` chiếm **`45.66%`** (`762,675` dòng) và `AMT_DOWN_PAYMENT` có giá trị âm bất thường (`min = -0.9`).
- **Tương quan & Cơ chế thiếu:** Phát hiện **`4` cặp Pearson $|r| > 0.9$** (`AMT_APPLICATION`–`AMT_GOODS_PRICE`: `0.9999`) và **`9` cặp Spearman $|\rho| > 0.9$**. **Little's MCAR Test** ($\chi^2 = 31340.55$, $\text{df} = 79$, $p < 0.05$) kết hợp bảng chéo xác nhận cơ chế **MAR**: cụm 6 cột hậu giải ngân thiếu **`100.00%`** ở nhóm `Refused` (nguồn *Target Leakage* cần loại bỏ cùng `CODE_REJECT_REASON`), còn `AMT_DOWN_PAYMENT` thiếu `93.59%` ở `Cash loans` so với `0.70%` ở `Consumer loans`.

### 1.2. Bảng so sánh định lượng Tiền xử lý Dạng Bảng (`02_preprocessing_tabular.ipynb`)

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

### 1.3. Thảo luận đánh đổi & Hạn chế (Phần A)
- **Đánh đổi *Accuracy–Scalability*:** Các thuật toán $O(n^2)$ (`k-NN`, `MICE`, `LOF`, `DBSCAN`, `t-SNE`) cung cấp bằng chứng định lượng sâu nhưng không thể chạy trực tiếp trên `1.32` triệu dòng; chiến lược lai **Batch phân tầng (`30k`) + Chunk-based $O(n)$ (`1.32M`)** giải quyết trọn vẹn bài toán bộ nhớ mà không đánh mất dữ liệu đầu ra.
- **Đánh đổi *Precision–Recall*:** `SMOTE` nâng `Recall macro` lên `0.7577` nhưng kéo `Precision macro` giảm từ `0.8339` xuống `0.7005`. Do `AUC-ROC` ổn định quanh `0.835–0.840`, bước mô hình hóa sau này có thể kết hợp `class_weight="balanced"` hoặc *threshold tuning* trên tập dữ liệu sạch đã xuất.

---

## 2. Tổng hợp Phần B — Dữ liệu Văn bản (`IMDB Dataset of 50K Movie Reviews`)

### 2.1. Tóm tắt phát hiện từ Text EDA (`03_EDA_text.ipynb`)
- **Quy mô & Nhiễu định dạng:** `50,000` bài đánh giá phim cân bằng tuyệt đối (`25,000 positive` / `25,000 negative`), `0` giá trị thiếu, `418` bài trùng lặp (`0.84%`) và **`29,200` mẫu (`58.4%`) chứa thẻ HTML `<br />`**.
- **Độ dài & Kiểm định Mann-Whitney U:** Trung bình `~230` từ/bài (`positive`: `232.85`, trung vị `172.0`; `negative`: `229.46`, trung vị `174.0`) với đuôi phải dài vượt `500–1,000` từ. `word_len` khác biệt nhẹ có ý nghĩa thống kê ($p = 0.0287 < 0.05$) do cỡ mẫu lớn, còn `char_len` không khác biệt ($p = 0.1733$) $\Rightarrow$ độ dài không phải tín hiệu phân loại mạnh nhưng là cảnh báo sớm cho giới hạn `256` token của Transformer.
- **Từ vựng, TTR & Định luật Zipf:** `TTR` toàn tập = **`0.00849`** ($|V|=99,420$, $N=11,709,196$, giảm từ `~0.0124` từng lớp theo hiệu ứng bão hòa Heaps). Phân phối tần suất khớp chặt Định luật Zipf với **$R^2 = 0.9723$**, hệ số góc **$\alpha = 1.7416$** (đuôi dài tên riêng/từ hiếm).

### 2.2. Bảng so sánh định lượng Tiền xử lý Văn bản (`04_preprocessing_text.ipynb`)

| Hạng mục | Phương pháp so sánh | Chỉ số định lượng chính | Kết luận & Lựa chọn |
| :--- | :--- | :--- | :--- |
| **Chuẩn hóa văn bản** | Lowercase $\rightarrow$ HTML/URL/@/# $\rightarrow$ Ký tự đặc biệt & số $\rightarrow$ Khoảng trắng | Từ vựng giảm `136,699` $\rightarrow$ **`49,958`** (`-63.45%` tổng thể, riêng bước 3 giảm `-57.45%`); `avg_chars`: `1309.00` $\rightarrow$ `1247.89` | Loại bỏ markup & dấu câu dính từ giúp giảm mạnh nhiễu mà vẫn bảo toàn dấu nháy đơn trong từ phủ định (`don't`, `isn't`). |
| **4 chiến lược Tokenization** | Word, Sentence, Character, Subword BPE (`tokenizers`) | `Word`: OOV `1.257%`; `Sentence`: OOV `97.647%`; `Char`: OOV `0%` (dài `1230.04`); **`BPE (7,932)`**: **OOV `0.000%`**, dài `264.02` | **Subword BPE** đạt điểm cân bằng Pareto tối ưu: nén từ điển `-83%` so với Word-level, triệt tiêu OOV và chỉ tăng độ dài `+14.4%`. |
| **Loại bỏ Stop words** | Trước vs Sau lọc stop words (`NLTK`) | Vocab: `46,591` $\rightarrow$ `46,447`; `NB Acc/F1`: `0.8435` $\rightarrow$ **`0.8545`** (`+1.10%`); `mean MI`: `0.000528` $\rightarrow$ `0.000487` | Cải thiện rõ `Naive Bayes`, nhưng `mean MI` giảm nhẹ do danh sách mặc định xóa nhầm từ phủ định (`not`, `no`, `never`). |
| **Stemming & Lemmatization** | Raw, Porter, Snowball, WordNet Lemmatizer | `Raw`: F1=`0.8686`; `Porter`: collision `32.34%` (F1=`0.8668`); `Snowball`: `33.29%` (F1=`0.8659`); **`WordNet`**: **`10.79%`** (F1=**`0.8678`**) | Lemmatization ít gộp nhầm từ khác sắc thái hơn Stemming; trên tập đủ lớn, giữ nguyên biến thể hình thái vẫn bảo toàn tín hiệu tốt nhất. |
| **Vector hóa không gian** | BoW, TF-IDF (`1,2,3-gram`), Word2Vec (`PyTorch 64d`) | `BoW`: sparsity `98.78%`, sil=`0.0077`; `TF-IDF`: sparsity `98.65%`, sil=`0.0029`; **`Word2Vec`**: sparsity **`0%`**, **sil=`0.0170`** | Word2Vec tự cài bằng PyTorch nén chiều >`150×` và đạt Silhouette cao nhất, nhưng bị hiện tượng *mean-pooling collapse* (`cos ~ 0.95`). |
| **Sentence Transformer (`Nâng cao`)** | TF-IDF (`1,2-gram`) vs `all-MiniLM-L6-v2` (`384d`) | `K-Means silhouette`: TF-IDF `0.0087` vs **MiniLM `0.0594`** (`~6.8×`); `LinearSVC F1`: **TF-IDF `0.8530`** vs MiniLM `0.7749` | `MiniLM` vượt trội ở gom cụm ngữ nghĩa, nhưng thua `TF-IDF` (`-7.81%`) ở phân loại review dài do bị cắt chuỗi tại `256` wordpieces. |

### 2.3. Thảo luận đánh đổi & Hạn chế (Phần B)
- **Giới hạn ngữ cảnh của Embedding tiền huấn luyện:** `all-MiniLM-L6-v2` tối ưu cho tương đồng ngữ nghĩa câu ngắn ($\le 256$ token), nên khi gặp bài review phim dài (> `230` từ trung bình) sẽ mất câu kết luận cuối bài và thua `TF-IDF (1,2-gram)` ở tác vụ phân loại cực tính.
- **Lọc Stop words & Khử trùng lặp:** Trong phân tích cảm xúc thực tế, cần dùng danh sách *stop words* tùy chỉnh (giữ lại `not`, `no`, `never`) và khử `418` bản ghi trùng lặp trước khi chia `Train / Test` để loại bỏ hoàn toàn nguy cơ rò rỉ dữ liệu.

---

## 3. Đối chiếu Tổng thể giữa Dữ liệu Bảng và Văn bản

| Khía cạnh | Phần A — Dữ liệu Dạng Bảng (*Tabular*) | Phần B — Dữ liệu Văn bản (*Text*) |
| :--- | :--- | :--- |
| **Nguồn nhiễu đặc trưng** | Placeholder số (`365243.0`, `-1`), giá trị âm lỗi (`-0.9`), thiếu có cấu trúc MAR và biến rò rỉ hậu nghiệm. | Thẻ HTML `<br />` (`58.4%`), dấu câu dính từ, hư từ áp đảo và đuôi từ hiếm Zipf ($\alpha = 1.74$). |
| **Thách thức quy mô & chiều** | Số dòng rất lớn (`1.32M` dòng) nhưng số chiều gọn (`25` đặc trưng) $\rightarrow$ dùng **Batch đối chứng + Chunk-based**. | Số dòng vừa (`50k` dòng) nhưng số chiều từ vựng khổng lồ (`~100k` từ thô) $\rightarrow$ dùng **BPE / TF-IDF / Embedding dày**. |
| **Bài toán mất cân bằng** | Mất cân bằng rõ (`78.10%` vs `21.90%`) $\rightarrow$ cần `SMOTE` / `class_weight` / *threshold tuning*. | Cân bằng tuyệt đối (`50%` vs `50%`) $\rightarrow$ tập trung vào chất lượng biểu diễn ngữ nghĩa & cực tính. |
| **Rủi ro Data Leakage chính** | Biến hậu giải ngân (`DAYS_*`, `CODE_REJECT_REASON`), Target Encoding không OOF, resampling trước khi split. | Fit từ điển/`BPE`/`TF-IDF` trên toàn tập trước khi split; văn bản trùng lặp rơi vào cả `Train` và `Test`. |

---

## 4. Kết luận & Bài học Rút ra

- **Không có kỹ thuật tiền xử lý "vạn năng":** Mọi quyết định trong pipeline phải xuất phát từ kiểm định thống kê (`D'Agostino-Pearson`, `Little's MCAR`, `KS test`, `Levene`, `VIF`, `Mann-Whitney U`) gắn liền với đặc thù bài toán — ví dụ giữ lại khoản vay ngoại lai giá trị lớn và biến cờ `0/1` ở Phần A, hay bảo toàn từ phủ định và để ý giới hạn `256` token ở Phần B.
- **Phân tách chiến lược xử lý theo quy mô dữ liệu:** Kết hợp **lấy mẫu phân tầng cố định** cho EDA/đối chứng thuật toán $O(n^2)$ với **xử lý theo chunk (`Global Fit + Chunk-wise Transform`)** cho pipeline chính $O(n)$ đảm bảo đồng thời tính học thuật, hiệu năng RAM và bảo toàn `100%` dữ liệu sạch đầu ra.
- **Chống rò rỉ dữ liệu là nguyên tắc sống còn:** Khóa ranh giới `Train / Test` phân tầng ngay từ đầu trước mọi bước học tham số và luôn đánh giá trên tập `Test` gốc chưa tái cân bằng là điều kiện bắt buộc để kết quả phản ánh trung thực năng lực mô hình ngoài thực tế.

---

## 5. Tài liệu & Nguồn dữ liệu Tham khảo

- **Dữ liệu Phần A (Tabular):** [Home Credit Default Risk (`previous_application.csv`) — Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data)
- **Dữ liệu Phần B (Text):** [IMDB Dataset of 50K Movie Reviews — Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup)
- **Mô hình tiền huấn luyện (Phần B):** [Sentence Transformer `all-MiniLM-L6-v2` — Hugging Face](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- **Đề bài gốc:** [Course Lab Book — Data Preprocessing (HCMUS CS)](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)
- **Tham khảo EDA Home Credit:** [Home Credit Complete EDA + Feature Importance — Kaggle (codename007)](https://www.kaggle.com/code/codename007/home-credit-complete-eda-feature-importance#6.-Pearson-Correlation-of-features)
