# Giới thiệu Đồ án Tiền xử lý Dữ liệu

Trang mở đầu tổng quan mục tiêu, tập dữ liệu lựa chọn và quy trình thực hiện xuyên suốt đồ án **Tiền xử lý Dữ liệu** (môn *Khai thác Dữ liệu và Ứng dụng* — HCMUS).

- **Sinh viên thực hiện:** Nguyễn Thanh Tùng — **MSSV:** `24127583`
- **Repository mã nguồn:** [github.com/Thanhtung46/24127583](https://github.com/Thanhtung46/24127583)
- **Jupyter Book (GitHub Pages):** [thanhtung46.github.io/24127583](https://thanhtung46.github.io/24127583/)

---

## Tập dữ liệu lựa chọn

| Phần | Dạng dữ liệu | Tập dữ liệu | Nguồn công khai |
| :--- | :--- | :--- | :--- |
| **Phần (a)** | Dữ liệu dạng bảng (*Tabular*) | `previous_application.csv` (*Home Credit Default Risk*, lọc 2 lớp `Approved` vs `Refused`: `1,327,459` dòng × `38` cột) | [Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data) |
| **Phần (b)** | Dữ liệu văn bản (*Text*) | `IMDB Dataset of 50K Movie Reviews` (`50,000` bài đánh giá phim, cân bằng 2 nhãn `positive` / `negative`) | [Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup) |

---

## Cấu trúc cuốn Book

1. **[Phần (a) — EDA Chuyên sâu: Dữ liệu Dạng Bảng](./01_EDA_tabular.ipynb):** Kiểm định phân phối (`D'Agostino-Pearson`), tương quan đa biến (`Pearson`/`Spearman`), phân tích dữ liệu thiếu (`missingno` & `Little's MCAR Test`).
2. **[Phần (a) — Pipeline Tiền xử lý & Đánh giá: Dữ liệu Dạng Bảng](./02_preprocessing_tabular.ipynb):** Điền khuyết có kiểm soát (5 chiến lược), phát hiện ngoại lai (4 phương pháp + Jaccard & KS test), chuẩn hóa (`Levene's test`), mã hóa biến phân loại (`OOF Target Encoding`, `Binary`, `Frequency` + VIF), chọn lọc & giảm chiều đặc trưng 3 tầng, và xử lý mất cân bằng lớp (`SMOTE`, `ADASYN`, `Random Under-sampling`).
3. **[Phần (b) — Phân tích Thống kê Văn bản (Text EDA)](./03_EDA_text.ipynb):** Phân phối độ dài & kiểm định `Mann-Whitney U`, Top-50 từ phổ biến, `Word Cloud` (`matplotlib`), `Type-Token Ratio (TTR)` và kiểm tra `Định luật Zipf` (*log-log plot*).
4. **[Phần (b) — Pipeline Tiền xử lý & Đánh giá: Dữ liệu Văn bản](./04_preprocessing_text.ipynb):** Pipeline chuẩn hóa văn bản, 4 chiến lược Tokenization (`Word`, `Sentence`, `Char`, `Subword BPE`), Stop words (`MI` & `Naive Bayes`), Stemming/Lemmatization (`Collision rate` & `5-fold CV`), Vector hóa (`BoW`, `TF-IDF`, `Word2Vec` tự cài bằng `PyTorch`) và `Sentence Transformer` (`all-MiniLM-L6-v2`).
5. **[Báo cáo Tổng hợp: Phân tích So sánh & Thảo luận](./report.md):** Tổng kết số liệu định lượng xuyên suốt cả 2 phần, phân tích đánh đổi và bài học rút ra.
