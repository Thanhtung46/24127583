# Phần A — Dữ liệu Dạng Bảng (Tabular)

Dữ liệu tài chính dạng bảng trông có vẻ ngăn nắp khi được xếp ngay ngắn thành hàng và cột, nhưng đằng sau lớp vỏ có cấu trúc ấy lại ẩn chứa hàng loạt cạm bẫy thực tế: mã giá trị thay thế (*placeholder*) đội lốt số học, dữ liệu thiếu có cấu trúc phụ thuộc quy trình nghiệp vụ và những biến hậu giải ngân có thể làm rò rỉ hoàn toàn biến mục tiêu. Phần A đi trọn vẹn từ khâu chẩn đoán đến xây dựng pipeline tiền xử lý có khả năng mở rộng trên tập **`previous_application.csv`** (*Home Credit Default Risk*), tập trung vào bài toán phân loại nhị phân quyết định thẩm định tín dụng **`Approved` (`TARGET = 0`, `78.10%`) vs `Refused` (`TARGET = 1`, `21.90%`)** trên **`1,327,459`** bản ghi.

## 1. Lộ trình Phần A

Hai chương của Phần A nối tiếp nhau theo tư duy *chẩn đoán trước, can thiệp sau*: mọi quyết định ở Phần II đều bám sát bằng chứng thống kê đã kiểm chứng ở Phần I.

- **[Phần I: Phân tích Thống kê Khám phá (EDA)](./01_EDA_tabular.ipynb):** Khám phá cấu trúc tập gốc `1,670,214 × 37`, kiểm định phân phối chuẩn (`D'Agostino-Pearson`), tương quan đa biến (`Pearson` / `Spearman`), giải phẫu thiếu tường minh & thiếu ẩn (`missingno`, `Little's MCAR Test`, `365243.0`, `-1`), đối chiếu đặc trưng theo trạng thái hợp đồng và chốt định nghĩa bài toán nhị phân.
- **[Phần II: Pipeline Tiền xử lý & Đánh giá Định lượng](./02_preprocessing_tabular.ipynb):** Làm sạch & khóa ranh giới `Train / Test` hai tầng chống rò rỉ dữ liệu, đánh giá điền khuyết (`10%` MCAR RMSE), phát hiện ngoại lai (`Jaccard` & `KS test`), chuẩn hóa có kiểm định (`Levene's test` & `Violin plot`), mã hóa biến phân loại (`5-fold OOF Target Encoding`, `Binary`, `Frequency` + `VIF`), lựa chọn & giảm chiều 3 tầng (`5-fold CV F1-macro`, `PCA`, `t-SNE`), xử lý mất cân bằng lớp (`SMOTE`, `ADASYN`, `Under-sampling`) và triển khai **Chunk-based** trên toàn bộ `1,327,459` bản ghi.

## 2. Nguồn dữ liệu

- **Tập dữ liệu:** [Home Credit Default Risk (`previous_application.csv`) — Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data)
