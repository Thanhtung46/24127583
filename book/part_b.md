# Phần B — Dữ liệu Văn bản (Text)

Phần B trình bày toàn bộ quy trình khám phá thống kê và tiền xử lý ngôn ngữ tự nhiên trên tập dữ liệu **`IMDB Dataset of 50K Movie Reviews`**, gồm `50,000` bài đánh giá phim tiếng Anh cân bằng hai nhãn cảm xúc **`positive` (`25,000`)** và **`negative` (`25,000`)**.

## 1. Cấu trúc Phần B

- **[Phần I: Phân tích Thống kê Văn bản (Text EDA)](./03_EDA_text.ipynb):** Khảo sát chất lượng văn bản (`<br />`, trùng lặp), phân phối độ dài & kiểm định `Mann-Whitney U`, Top-50 từ phổ biến, `Word Cloud` (tự cài đặt bằng `matplotlib`), `Type-Token Ratio (TTR)` và kiểm chứng **Định luật Zipf** (*log-log plot*).
- **[Phần II: Pipeline Tiền xử lý & Đánh giá Văn bản](./04_preprocessing_text.ipynb):** Chuẩn hóa văn bản 4 bước, so sánh 4 chiến lược Tokenization (`Word`, `Sentence`, `Char`, `Subword BPE`), đánh giá Stop words (`MI` & `Naive Bayes`), Stemming/Lemmatization (`Collision rate` & `5-fold CV`), Vector hóa (`BoW`, `TF-IDF`, `Word2Vec` tự cài bằng `PyTorch`) và **Sentence Transformer** (`all-MiniLM-L6-v2`).

## 2. Nguồn dữ liệu & Mô hình

- **Tập dữ liệu:** [IMDB Dataset of 50K Movie Reviews — Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup)
- **Mô hình tiền huấn luyện:** [Sentence Transformer `all-MiniLM-L6-v2` — Hugging Face](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
