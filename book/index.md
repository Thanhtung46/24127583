# Giới thiệu Đồ án Tiền xử lý Dữ liệu

Trong mọi dự án Khoa học Dữ liệu thực tế, chất lượng của mô hình ít khi được quyết định ở bước chọn thuật toán cuối cùng, mà được định đoạt ngay từ cách chúng ta đọc hiểu, làm sạch và tái cấu trúc dữ liệu thô. Cuốn sách này trình bày trọn vẹn hành trình từ Phân tích Thống kê Khám phá (EDA) đến thiết kế Pipeline Tiền xử lý chống rò rỉ dữ liệu (*Anti-Data Leakage*) và đánh giá định lượng trên hai thế giới dữ liệu đối lập — dữ liệu dạng bảng quy mô triệu dòng và dữ liệu văn bản phi cấu trúc — trong khuôn khổ đồ án môn **Khai thác Dữ liệu và Ứng dụng** (*Data Mining and Applications*, HCMUS).

---

## 1. Thông tin Đồ án

Mọi mã nguồn, dữ liệu đã xử lý bằng kịch bản tái sản xuất và bản xuất bản Jupyter Book của đồ án đều được công khai để người đọc có thể kiểm chứng độc lập từng con số và biểu đồ.

- **Sinh viên thực hiện:** Nguyễn Thanh Tùng — **MSSV:** `24127583`
- **Môn học:** Khai thác Dữ liệu và Ứng dụng (*Data Mining and Applications*)
- **Repository mã nguồn:** [github.com/Thanhtung46/24127583](https://github.com/Thanhtung46/24127583)
- **Jupyter Book (GitHub Pages):** [thanhtung46.github.io/24127583](https://thanhtung46.github.io/24127583/)

---

## 2. Tập dữ liệu & Chiến lược Xử lý

Hai tập dữ liệu được lựa chọn đại diện cho hai bài toán thực chiến hoàn toàn khác nhau về cấu trúc, nguồn nhiễu và áp lực tính toán. Nếu dữ liệu tín dụng dạng bảng đặt ra bài toán mở rộng quy mô trên hơn một triệu bản ghi cùng các giá trị thiếu ẩn và mất cân bằng lớp, thì kho đánh giá phim lại thách thức ở chiều không gian từ vựng khổng lồ, nhiễu định dạng web và giới hạn ngữ cảnh của mô hình ngôn ngữ.

| Phần | Dạng dữ liệu | Tập dữ liệu & Quy mô | Chiến lược xử lý dữ liệu | Nguồn công khai |
| :--- | :--- | :--- | :--- | :--- |
| **Phần A** | Dữ liệu dạng bảng (*Tabular*) | `previous_application.csv` (*Home Credit Default Risk*): `1,670,214 × 37` gốc $\rightarrow$ lọc nhị phân `Approved` (`78.10%`) vs `Refused` (`21.90%`): **`1,327,459 × 38`** | **EDA:** thống kê trên toàn tập + lấy mẫu phân tầng (`20k–50k`) cho đồ thị/kiểm định nặng.<br>**Tiền xử lý:** batch phân tầng (`30k`) cho thuật toán $O(n^2)$ + **chunk-based (`100k`/chunk)** trên toàn tập `1.32M` dòng. | [Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data) |
| **Phần B** | Dữ liệu văn bản (*Text*) | `IMDB Dataset of 50K Movie Reviews`: **`50,000`** bài đánh giá phim, cân bằng 2 nhãn (`25,000 positive` / `25,000 negative`), `58.40%` chứa thẻ HTML `<br />` | **EDA:** phân tích trên toàn bộ `50,000` mẫu (kết hợp mẫu phân tầng `2k–3k` cho gắn nhãn từ loại & chủ đề).<br>**Tiền xử lý:** mẫu phân tầng `10,000` văn bản (`8,000` train / `2,000` test) để đánh giá công bằng các chiến lược Tokenization, Vector hóa & Embedding. | [Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup) |

**Nhận xét:** Cách phân tầng chiến lược xử lý ở bảng trên phản ánh trực tiếp bản chất tài nguyên của từng miền dữ liệu. Thay vì áp một công thức lấy mẫu cứng nhắc cho mọi tác vụ, chúng ta kết hợp thống kê toàn tập, mẫu phân tầng đối chứng cho các thuật toán độ phức tạp $O(n^2)$ và xử lý nối tiếp theo *chunk* $O(n)$ nhằm đảm bảo đồng thời chiều sâu học thuật lẫn khả năng vận hành ổn định khi build sách.

---

## 3. Cấu trúc Cuốn Sách

Cuốn sách được tổ chức theo hai mạch song song — mỗi phần đều đi từ chẩn đoán dữ liệu (EDA) sang thiết kế thực nghiệm có kiểm định (Preprocessing) — trước khi hội tụ lại ở chương báo cáo tổng hợp cuối cùng.

### [Phần A: Dữ liệu Dạng Bảng (*Tabular*)](./part_a.md)
- **[Phần I: Phân tích Thống kê Khám phá (EDA)](./01_EDA_tabular.ipynb):** Khảo sát cấu trúc `1.67M` bản ghi gốc, kiểm định phân phối chuẩn (`D'Agostino-Pearson`), tương quan đa biến (`Pearson` / `Spearman`), phân tích thiếu tường minh & thiếu ẩn (`missingno`, `Little's MCAR Test`, `365243.0`, `-1`), khảo sát đặc trưng theo trạng thái và chốt bài toán nhị phân.
- **[Phần II: Pipeline Tiền xử lý & Đánh giá Định lượng](./02_preprocessing_tabular.ipynb):** Làm sạch & chia `Train / Test` hai tầng, điền khuyết 7 cấu hình (`10%` MCAR RMSE), phát hiện ngoại lai 4 nhóm (`Jaccard` & `KS test`), chuẩn hóa (`Levene's test` & `Violin plot`), mã hóa biến phân loại (`5-fold OOF Target Encoding`, `Binary`, `Frequency` + `VIF`), chọn lọc & giảm chiều 3 tầng (`5-fold CV F1-macro`, `PCA`, `t-SNE`), xử lý mất cân bằng lớp (`SMOTE`, `ADASYN`, `Under-sampling`) và triển khai **Chunk-based** trên toàn bộ `1,327,459` bản ghi.

### [Phần B: Dữ liệu Văn bản (*Text*)](./part_b.md)
- **[Phần I: Phân tích Thống kê Văn bản (Text EDA)](./03_EDA_text.ipynb):** Kiểm toán chất lượng dữ liệu (`<br />`, ký tự ngoài ASCII, URL, trùng lặp & xung đột nhãn), thống kê độ dài tài liệu/câu & kiểm định `Mann-Whitney U`, phân tích từ vựng (`Word Cloud` bằng `matplotlib`, `TTR`, `Zipf`, *stopwords*, `Bigram`), phân tích ngôn ngữ (`POS Tagging`, mật độ ngôn ngữ) và phân tích ngữ nghĩa khám phá (`NMF`, `Cosine Similarity`, `K-Means`, `TruncatedSVD 2D`).
- **[Phần II: Pipeline Tiền xử lý & Đánh giá Văn bản](./04_preprocessing_text.ipynb):** Chuẩn hóa văn bản 4 bước, so sánh 4 chiến lược Tokenization (`Word`, `Sentence`, `Char`, `Subword BPE`), đánh giá Stop words (`MI` & `Naive Bayes`), Stemming/Lemmatization (`Collision rate` & `5-fold CV`), Vector hóa (`BoW`, `TF-IDF`, `Word2Vec` tự cài bằng `PyTorch`) và **Sentence Transformer** (`all-MiniLM-L6-v2`).

### Tổng kết
- **[Báo cáo Tổng hợp & Thảo luận](./report.md):** Tổng kết bảng so sánh định lượng xuyên suốt cả hai phần, đối chiếu trực diện giữa dữ liệu bảng và văn bản, phân tích các đánh đổi kỹ thuật và đúc kết bài học thực tiễn.

---

## 4. Nguyên tắc Thiết kế & Tái sản xuất

Xuyên suốt bốn chương thực nghiệm, toàn bộ mã nguồn đều tuân thủ ba kỷ luật kỹ thuật bất biến. Thứ nhất là **chống rò rỉ dữ liệu tuyệt đối (*Anti-Data Leakage*)**: mọi biến hậu nghiệm đều bị cô lập ngay từ đầu, ranh giới `Train / Test` phân tầng luôn được khóa trước khi `fit` bất kỳ bộ biến đổi nào (`Imputer`, `Scaler`, `OOF Target Encoding`, `BPE`, `TF-IDF`, `SMOTE`), và mọi mô hình đều được đánh giá trên tập `Test` gốc chưa tái cân bằng. Thứ hai là **tính tái sản xuất (*Reproducibility*)** với hằng số `RANDOM_STATE = 42` được cố định xuyên suốt các bước chia tập, lấy mẫu, huấn luyện và trực quan hóa. Thứ ba là **kỷ luật thư viện**: chỉ sử dụng các thư viện trong danh sách cho phép của môn học và chủ động tự cài đặt các thành phần chuyên sâu (`Word Cloud`, `Little's MCAR Test`, `OOF Target Encoding`, `Binary Encoding`, `Skip-gram Word2Vec` bằng `PyTorch`).

---

## 5. Tài liệu & Nguồn dữ liệu Tham khảo

- **Dữ liệu Phần A (Tabular):** [Home Credit Default Risk (`previous_application.csv`) — Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data)
- **Dữ liệu Phần B (Text):** [IMDB Dataset of 50K Movie Reviews — Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup)
- **Mô hình tiền huấn luyện (Phần B):** [Sentence Transformer `all-MiniLM-L6-v2` — Hugging Face](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- **Đề bài gốc:** [Course Lab Book — Data Preprocessing (HCMUS CS)](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)
- **Tham khảo EDA Home Credit:** [Home Credit Complete EDA + Feature Importance — Kaggle (codename007)](https://www.kaggle.com/code/codename007/home-credit-complete-eda-feature-importance#6.-Pearson-Correlation-of-features)
- **Tham khảo Text EDA & Sentiment Analysis (IMDB):** [Sentiment Analysis: Cleaning, EDA, BERT (88% Acc) — Kaggle (madz2000)](https://www.kaggle.com/code/madz2000/sentiment-analysis-cleaning-eda-bert-88-acc#Description-of-Dataset)
