# Đồ án Tiền xử lý Dữ liệu (Data Preprocessing)

Đồ án cá nhân môn **Khai thác Dữ liệu và Ứng dụng** (HCMUS) — xây dựng quy trình Phân tích Thống kê Khám phá (EDA), thiết kế Pipeline Tiền xử lý chống rò rỉ dữ liệu (*Anti-Data Leakage*) và đánh giá định lượng trên cả hai dạng dữ liệu: **Dữ liệu Dạng Bảng (Phần A)** và **Dữ liệu Văn bản (Phần B)**, xuất bản thành một cuốn **Jupyter Book** duy nhất trên GitHub Pages.

---

## 1. Thông tin sinh viên

- **Họ và tên:** Nguyễn Thanh Tùng
- **MSSV:** `24127583`
- **Môn học:** Khai thác Dữ liệu và Ứng dụng (*Data Mining and Applications*)
- **Repository:** [https://github.com/Thanhtung46/24127583](https://github.com/Thanhtung46/24127583)
- **Jupyter Book (GitHub Pages):** [https://thanhtung46.github.io/24127583/](https://thanhtung46.github.io/24127583/)

---

## 2. Mô tả tập dữ liệu & Chiến lược xử lý

### Phần A — Dữ liệu Dạng Bảng (*Tabular Data*)
- **Tập dữ liệu:** `previous_application.csv` (*Home Credit Default Risk*)
- **Nguồn công khai:** [Home Credit Default Risk — Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data)
- **Mô tả:** Gồm `1,670,214` bản ghi gốc × `37` thuộc tính (`19` số, `15` phân loại, `2` ID, `1` trạng thái; `14` cột thiếu $\ge 5\%$). Đồ án chốt bài toán phân loại nhị phân **`Approved` (`78.10%`, `TARGET = 0`) vs `Refused` (`21.90%`, `TARGET = 1`)** trên **`1,327,459` bản ghi × `38` cột**.
- **Chiến lược dữ liệu lớn:**
  - **EDA (`01_EDA_tabular.ipynb`):** Thống kê tổng quát, kiểm định phân phối chuẩn (`D'Agostino-Pearson`) và tương quan chạy trên toàn tập `1.67M` dòng; các biểu đồ mật độ lớn và kiểm định nặng (`Histogram/KDE`, `missingno`, `Little's MCAR Test`, `Boxplot`) dùng **lấy mẫu phân tầng cố định** (`20,000`–`50,000` dòng, `RANDOM_STATE = 42`).
  - **Tiền xử lý (`02_preprocessing_tabular.ipynb`):** Đánh giá các thuật toán độ phức tạp $O(n^2)$ (`k-NN`, `MICE`, `LOF`, `DBSCAN`, `t-SNE`, `RFECV`, `SMOTE/ADASYN`) trên **batch phân tầng `30,000` dòng** (`24,000` train / `6,000` test); sau đó `fit` toàn cục pipeline tối ưu $O(n)$ trên `X_train_full` và xử lý theo **chunk (`100,000` dòng/chunk)** trên toàn bộ `1,327,459` bản ghi (`1,061,967` train / `265,492` test).

### Phần B — Dữ liệu Văn bản (*Text Data*)
- **Tập dữ liệu:** `IMDB Dataset of 50K Movie Reviews`
- **Nguồn công khai:** [Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup — Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup)
- **Mô tả:** `50,000` bài đánh giá phim tiếng Anh cân bằng tuyệt đối (`25,000 positive` / `25,000 negative`), `418` bài trùng lặp và `29,202` mẫu (`58.40%`) chứa thẻ HTML `<br />`.
- **Chiến lược xử lý:**
  - **Text EDA (`03_EDA_text.ipynb`):** Phân tích toàn bộ `50,000` mẫu (`Mann-Whitney U`, `Word Cloud` tự cài `matplotlib`, Top-50 từ, `TTR`, `Định luật Zipf`).
  - **Tiền xử lý (`04_preprocessing_text.ipynb`):** Tách `Train / Test` phân tầng (`8,000` / `2,000`) chống rò rỉ dữ liệu; so sánh 4 bước chuẩn hóa, 4 chiến lược Tokenization (`BPE`), Stop words (`MI` & `Naive Bayes`), Stemming/Lemmatization (`Collision rate` & `5-fold CV`), Vector hóa (`BoW`, `TF-IDF`, `Word2Vec` tự cài bằng `PyTorch`) và **Sentence Transformer (`all-MiniLM-L6-v2`)**.

---

## 3. Cấu trúc Repository

```text
24127583/
├── .github/workflows/deploy.yml      # GitHub Actions tự động build & deploy Jupyter Book lên GitHub Pages
├── README.md                         # Giới thiệu dự án, hướng dẫn cài đặt & build book
├── requirements.txt                  # Danh sách thư viện với phiên bản cố định
├── src/
│   └── data_utils.py                 # Hàm nạp dữ liệu, tự tải IMDB, lấy mẫu phân tầng & xử lý placeholder
├── book/                             # Mã nguồn Jupyter Book v2 (MyST)
│   ├── myst.yml                      # Cấu hình mục lục (Phần A/B -> Phần I/II) & outline_maxdepth: 1
│   ├── index.md                      # Trang mở đầu giới thiệu đồ án
│   ├── part_a.md                     # Trang tổng quan Phần A (Dữ liệu Dạng Bảng)
│   ├── 01_EDA_tabular.ipynb          # Phần A — Phần I: Phân tích Thống kê Khám phá (EDA)
│   ├── 02_preprocessing_tabular.ipynb# Phần A — Phần II: Pipeline Tiền xử lý & Đánh giá Định lượng
│   ├── part_b.md                     # Trang tổng quan Phần B (Dữ liệu Văn bản)
│   ├── 03_EDA_text.ipynb             # Phần B — Phần I: Phân tích Thống kê Văn bản (Text EDA)
│   ├── 04_preprocessing_text.ipynb   # Phần B — Phần II: Pipeline Tiền xử lý & Đánh giá Văn bản
│   └── report.md                     # Báo cáo Tổng hợp: Phân tích So sánh & Thảo luận
└── data/                             # Không đẩy lên Git (.gitignore)
    ├── raw/                          # previous_application.csv (Kaggle), IMDB Dataset.csv (tự tải từ HF)
    └── processed/                    # tabular_train_processed.csv, tabular_test_processed.csv
```

---

## 4. Hướng dẫn cài đặt, chuẩn bị dữ liệu & Build Book

### 4.1. Cài đặt môi trường Python
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4.2. Chuẩn bị dữ liệu (nếu chạy lại notebook từ đầu)
- **Phần A (`previous_application.csv`):** Tải từ [Kaggle — Home Credit Default Risk](https://www.kaggle.com/competitions/home-credit-default-risk/data) và đặt vào `data/raw/previous_application.csv`.
- **Phần B (`IMDB Dataset.csv`):** Được tải **tự động** từ Hugging Face thông qua hàm `load_imdb_reviews()` trong `src/data_utils.py`.

### 4.3. Build & Xem trước Jupyter Book cục bộ (Jupyter Book v2 / MyST)
```bash
cd book
../.venv/bin/jupyter-book start        # Xem trước trực tiếp tại http://localhost:3000
../.venv/bin/jupyter-book build --html # Build HTML tĩnh ra book/_build/html
```

### 4.4. Triển khai tự động lên GitHub Pages
Workflow [.github/workflows/deploy.yml](.github/workflows/deploy.yml) tự động cài `mystmd`, build `book/_build/html` với `BASE_URL=/24127583` và xuất bản lên **https://thanhtung46.github.io/24127583/** sau mỗi lần push lên nhánh `main` (chỉ cần bật *Settings → Pages → Source: GitHub Actions*).

---

## 5. Tài nguyên & Nguồn dữ liệu tham khảo

- **Dữ liệu Phần A (Tabular):** [Home Credit Default Risk (`previous_application.csv`) — Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data)
- **Dữ liệu Phần B (Text):** [IMDB Dataset of 50K Movie Reviews — Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup)
- **Mô hình tiền huấn luyện (Phần B):** [Sentence Transformer `all-MiniLM-L6-v2` — Hugging Face](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- **Đề bài gốc:** [Course Lab Book — Data Preprocessing (HCMUS CS)](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)
- **Tham khảo EDA Home Credit:** [Home Credit Complete EDA + Feature Importance — Kaggle (codename007)](https://www.kaggle.com/code/codename007/home-credit-complete-eda-feature-importance#6.-Pearson-Correlation-of-features)
- **Tham khảo Text EDA & Sentiment Analysis (IMDB):** [Sentiment Analysis: Cleaning, EDA, BERT (88% Acc) — Kaggle (madz2000)](https://www.kaggle.com/code/madz2000/sentiment-analysis-cleaning-eda-bert-88-acc#Description-of-Dataset)
