# Báo cáo Tổng hợp: Phân tích So sánh & Thảo luận

## 1. Tổng hợp kết quả Phần (a) — Dữ liệu Dạng Bảng (`previous_application.csv`)

### 1.1. Tóm tắt phát hiện từ EDA (`01_EDA_tabular.ipynb`)
- **Quy mô & Bài toán mục tiêu:** Từ 1,670,214 bản ghi gốc, lọc bài toán phân loại nhị phân quyết định thẩm định tín dụng **`Approved` (78.10%, 1,036,781 dòng) vs `Refused` (21.90%, 290,678 dòng)** — tổng **1,327,459 bản ghi × 38 cột**, không có dòng trùng lặp hoàn toàn.
- **Đặc trưng phân phối:** Kiểm định **D'Agostino-Pearson** bác bỏ giả thuyết phân phối chuẩn trên **19/19 thuộc tính số** ($p < 0.05$). Các biến tiền tệ lệch phải rất mạnh; các biến `DAYS_*` chứa giá trị placeholder `365243.0` (lên tới `70.39%` ở `DAYS_FIRST_DRAWING`).
- **Đa cộng tuyến sơ bộ:** Phát hiện 4 cặp tương quan Pearson $|r| > 0.9$ (mạnh nhất `AMT_APPLICATION`–`AMT_GOODS_PRICE`: `0.9999`) và 8 cặp Spearman $|\rho| > 0.9$.
- **Cơ chế thiếu dữ liệu:** Có 16 cột thiếu (12 cột $\ge 5\%$). Kiểm định **Little's MCAR test** ($\chi^2 = 29283.67, \text{df} = 79, p = 0.0000 < 0.05$) bác bỏ MCAR $\Rightarrow$ cơ chế **MAR** rõ rệt: nhóm 6 cột giải ngân thiếu `100.00%` ở hồ sơ `Refused` (vs `3.82%` ở `Approved`), còn `AMT_DOWN_PAYMENT` / `RATE_DOWN_PAYMENT` thiếu `90.04%` ở `Cash loans` (vs `0.26%` ở `Consumer loans`).

### 1.2. Tổng hợp so sánh định lượng các bước Tiền xử lý (`02_preprocessing_tabular.ipynb`)

| Hạng mục | Phương pháp so sánh | Chỉ số định lượng chính | Kết luận & Lựa chọn |
| :--- | :--- | :--- | :--- |
| **Điền khuyết (10% MCAR)** | Mean, Median, Mode, k-NN ($k=3,5,10$), MICE | `k-NN (k=10)`: **RMSE = 0.10479** (`MAE = 0.04870`); `MICE`: `0.11040`; `Median`: `0.14008`; `Mode`: `0.16383` | Các phương pháp đa biến vượt trội rõ rệt so với đơn biến nhờ tương quan giữa các biến tiền tệ. |
| **Phát hiện ngoại lai** | IQR, Z-score, IForest (`0.01, 0.05, 0.1`), LOF (`10, 20, 50`), DBSCAN | Tỉ lệ phát hiện: `IQR` 18.19%, `Z-score` 10.05%, `IForest(0.05)` 5.00%, `LOF` 5.00%, `DBSCAN` 0.91%; **KS test** sau loại IForest(0.05): `ks_stat` = 0.010–0.034 | LOF phát hiện bất thường cục bộ (Jaccard thấp với nhóm toàn cục). Giữ lại điểm cực trị và dùng chuẩn hóa kháng ngoại lai để không mất tín hiệu khoản vay lớn. |
| **Chuẩn hóa & Levene's test** | Min-Max, Z-score, RobustScaler, Quantile (`uniform`, `normal`) | `Levene's stat` trên `AMT_CREDIT`: Raw/Linear = `1183.80`; `Quantile (Uniform)` = **278.41**; `Quantile (Normal)` = `1665.08` | `Quantile (Uniform)` giảm chênh lệch phương sai mạnh nhất; `Quantile (Normal)` đưa biến lệch phải về dạng chuông đối xứng cho mô hình tuyến tính. |
| **Mã hóa & VIF** | One-Hot, Ordinal, Binary+OHE, Frequency, Target Encoding (OOF CV) | `OHE`: 108 cột (`max_vif = 5.25e11`, 51 cột > 10); `Binary+OHE`: 74 cột; **`Target Encoding (OOF CV)`**: **14 cột** (`max_vif = 29.21`, 4 cột > 10) | Out-of-Fold Target Encoding tránh được *target leakage*, nén gọn không gian đặc trưng và kiểm soát đa cộng tuyến tốt hơn hẳn One-Hot. |
| **Chọn & Giảm chiều** | ANOVA/Chi2/MI, RF/GB/RFECV, PCA, t-SNE | `RFECV` chọn **17/25** đặc trưng; 5-fold CV `F1-macro` đạt `0.6997` ($k=15$) $\rightarrow$ `0.7035` ($k=25$); **PCA** cần **5/25** thành phần đạt $\ge 90\%$ phương sai | Có thể rút gọn tập đặc trưng về 15–17 biến vẫn bảo toàn phần lớn hiệu năng; t-SNE 2D cho thấy biên phân tách còn giao thoa. |
| **Mất cân bằng lớp `[Nâng cao]`** | Baseline, SMOTE, ADASYN, Random Under-sampling *(đánh giá trên Test gốc)* | `Baseline`: P=0.8288, R=0.6746, F1=0.7092, AUC=0.8389<br>**`SMOTE`**: P=0.7044, **R=0.7612**, **F1=0.7194**, **AUC=0.8409** | **SMOTE** cân bằng tốt nhất giữa khả năng phát hiện hồ sơ `Refused` (Recall tăng +8.66%) và độ phân tách tổng thể (AUC cao nhất). |

### 1.3. Thảo luận đánh đổi & Hạn chế
- **Chi phí tính toán vs Độ chính xác:** `k-NN (k=10)` và `MICE` cho sai số điền khuyết thấp hơn ~25% so với `Median`, nhưng chi phí $O(n^2)$ không khả thi trực tiếp trên 1.33 triệu dòng nếu không lấy mẫu phân tầng hoặc phân cụm trước.
- **Đánh đổi Precision–Recall:** Khi tái cân bằng bằng `SMOTE`, Recall macro tăng mạnh giúp giảm bỏ sót hồ sơ rủi ro, nhưng Precision giảm từ `0.8288` xuống `0.7044` (tăng tỉ lệ cảnh báo nhầm) — cần điều chỉnh ngưỡng phân loại theo khẩu vị rủi ro thực tế của ngân hàng.

## 2. Tổng hợp kết quả Phần (b) — Dữ liệu Văn bản (`IMDB Dataset of 50K Movie Reviews`)

### 2.1. Tóm tắt phát hiện từ Text EDA (`03_EDA_text.ipynb`)
- **Quy mô & Đặc điểm:** `50,000` mẫu cân bằng tuyệt đối (`25,000 positive` / `25,000 negative`), `0` giá trị thiếu, `418` review trùng lặp, và **`29,200` mẫu (`58.4%`) chứa thẻ HTML `<br />`**.
- **Độ dài & Mann-Whitney U:** Trung bình ~230 từ/review; `word_len` khác biệt nhẹ có ý nghĩa thống kê ($p = 0.0287 < 0.05$), còn `char_len` không khác biệt ($p = 0.1733$).
- **Từ vựng & Zipf:** `TTR` toàn tập = `0.00849` ($|V|=99,420, N=11,709,196$). Biểu đồ log-log khớp chặt định luật Zipf với **$R^2 = 0.9723$**, hệ số góc **$\alpha = 1.7416$**.

### 2.2. Tổng hợp so sánh định lượng các kỹ thuật Tiền xử lý Văn bản (`04_preprocessing_text.ipynb`)

| Hạng mục | Phương pháp so sánh | Chỉ số định lượng chính | Kết luận & Lựa chọn |
| :--- | :--- | :--- | :--- |
| **Chuẩn hóa văn bản** | Lowercase $\rightarrow$ HTML/URL/@/# $\rightarrow$ Ký tự đặc biệt & số $\rightarrow$ Khoảng trắng | Từ vựng giảm từ `136,699` $\rightarrow$ `49,958` (`-63.45%` tổng thể); `avg_chars` giảm `1309.00` $\rightarrow$ `1247.89` | Loại bỏ dấu câu/HTML giảm mạnh nhiễu từ vựng mà vẫn giữ nguyên ý nghĩa từ phủ định. |
| **4 chiến lược Tokenization** | Word, Sentence, Character, Subword BPE (`tokenizers`) | `Word`: OOV `1.257%`; `Sentence`: OOV `97.647%`; `Char`: OOV `0%` (dài `1230.04`); **`BPE (7,932)`**: **OOV `0.000%`**, dài `264.02` | **Subword BPE** cân bằng tốt nhất giữa kích thước từ điển gọn và triệt tiêu OOV trên tập Test. |
| **Loại bỏ Stop words** | Trước vs Sau lọc stop words (`NLTK`) | Vocab: `46,591` $\rightarrow$ `46,447`; `NB Acc/F1`: `0.8435` $\rightarrow$ **`0.8545`**; `mean MI`: `0.000528` $\rightarrow$ `0.000487` | Cải thiện Naive Bayes (+1.10%), nhưng cần cẩn trọng vì stop words mặc định chứa từ phủ định (`not`, `no`). |
| **Stemming & Lemmatization** | Raw, Porter, Snowball, WordNet Lemmatizer | `Porter` collision `32.34%` (F1=`0.8668`); `Snowball` `33.29%` (F1=`0.8659`); **`WordNet`** `10.79%` (**F1=`0.8678`**) | Lemmatization ít làm gộp nhầm từ khác nghĩa hơn Stemming nên giữ hiệu năng CV5 tốt hơn. |
| **Vector hóa không gian** | BoW, TF-IDF (1,2,3-gram), Word2Vec (`PyTorch 64d`) | `BoW`: sparsity `98.78%`, sil=`0.0077`; `TF-IDF`: sparsity `98.65%`, sil=`0.0029`; **`Word2Vec`**: sparsity `0%`, **sil=`0.0170`** | Word2Vec tự cài bằng PyTorch tạo không gian dày gọn nhẹ và tách cụm tốt nhất trong 3 phương pháp. |
| **Sentence Transformer `[Nâng cao]`** | TF-IDF (1,2-gram) vs `all-MiniLM-L6-v2` (384d) | `K-Means silhouette`: TF-IDF `0.0087` vs **MiniLM `0.0594`**; `LinearSVC F1`: **TF-IDF `0.8530`** vs MiniLM `0.7749` | MiniLM vượt trội ở gom cụm ngữ nghĩa không giám sát (gấp ~6.8 lần), nhưng bị cắt chuỗi >256 token nên thua TF-IDF khi phân loại review dài. |

---

## 3. Kết luận & Bài học rút ra
- **Không có một kỹ thuật tiền xử lý "vạn năng":** Lựa chọn pipeline phải dựa trên kiểm định thống kê (`D'Agostino-Pearson`, `Little's MCAR`, `KS test`, `Levene`, `Mann-Whitney U`) và đặc thù bài toán (giữ ngoại lai khoản vay lớn ở Phần a; cân nhắc từ phủ định & độ dài văn bản ở Phần b).
- **Chống rò rỉ dữ liệu là nguyên tắc sống còn:** Tách `Train / Test` phân tầng trước mọi bước học tham số (`Imputer`, `Scaler`, `OOF Target Encoding`, `BPE`, `TF-IDF`, `SMOTE`) đảm bảo kết quả đánh giá phản ánh trung thực năng lực mô hình ngoài thực tế.
