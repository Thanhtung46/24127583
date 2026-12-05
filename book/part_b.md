# Phần B — Dữ liệu Văn bản (Text)

Rời khỏi thế giới bảng biểu có sẵn lược đồ cột, Phần B đưa chúng ta bước vào địa hạt của ngôn ngữ tự nhiên — nơi dữ liệu không tồn tại dưới dạng con số sẵn có mà là những chuỗi văn bản phi cấu trúc đầy nhiễu cào web, từ viết tắt phủ định và phần đuôi dài hàng chục nghìn từ hiếm. Trên tập chuẩn **`IMDB Dataset of 50K Movie Reviews`** gồm **`50,000`** bài đánh giá phim tiếng Anh cân bằng tuyệt đối hai nhãn cảm xúc **`positive` (`25,000`)** và **`negative` (`25,000`)**, chúng ta không làm sạch văn bản theo thói quen mà kiểm chứng định lượng tác động của từng bước chuẩn hóa, tách từ và biểu diễn ngữ nghĩa.

## 1. Lộ trình Phần B

Tương tự Phần A, hai chương của Phần B đi theo mạch từ kiểm toán và khám phá ngôn ngữ sang thực nghiệm so sánh các tầng biểu diễn văn bản.

- **[Phần I: Phân tích Thống kê Văn bản (Text EDA)](./03_EDA_text.ipynb):** Kiểm toán chất lượng dữ liệu (`<br />`, ký tự ngoài ASCII, URL, trùng lặp & xung đột nhãn), phân tích độ dài tài liệu/câu & kiểm định `Mann-Whitney U`, phân tích từ vựng (`Word Cloud` tự cài bằng `matplotlib`, `TTR`, **Định luật Zipf**, *stopwords*, `Bigram`), phân tích ngôn ngữ (`POS Tagging`, kiểm tra ngôn ngữ) và phân tích ngữ nghĩa khám phá (`NMF`, `Cosine Similarity`, `K-Means`, `TruncatedSVD 2D`).
- **[Phần II: Pipeline Tiền xử lý & Đánh giá Văn bản](./04_preprocessing_text.ipynb):** Chuẩn hóa văn bản 4 bước có bảo toàn phủ định, so sánh 4 chiến lược Tokenization (`Word`, `Sentence`, `Char`, `Subword BPE`), đánh giá tác động hai mặt của lọc *stop words* (`MI` & `Naive Bayes`), đối chiếu Stemming/Lemmatization (`Collision rate` & `5-fold CV`), Vector hóa (`BoW`, `TF-IDF`, `Word2Vec` tự cài bằng `PyTorch`) và **Sentence Transformer** (`all-MiniLM-L6-v2`).

## 2. Nguồn dữ liệu & Mô hình

- **Tập dữ liệu:** [IMDB Dataset of 50K Movie Reviews — Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup)
- **Mô hình tiền huấn luyện:** [Sentence Transformer `all-MiniLM-L6-v2` — Hugging Face](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- **Tham khảo Text EDA & Sentiment Analysis (IMDB):** [Sentiment Analysis: Cleaning, EDA, BERT (88% Acc) — Kaggle (madz2000)](https://www.kaggle.com/code/madz2000/sentiment-analysis-cleaning-eda-bert-88-acc#Description-of-Dataset)
