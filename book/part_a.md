# Phần A — Dữ liệu Dạng Bảng (Tabular)

Phần A trình bày toàn bộ quy trình khám phá và tiền xử lý trên tập dữ liệu **`previous_application.csv`** (*Home Credit Default Risk*), tập trung vào bài toán phân loại nhị phân quyết định thẩm định tín dụng **`Approved` (`TARGET = 0`, `78.10%`) vs `Refused` (`TARGET = 1`, `21.90%`)** trên `1,327,459` bản ghi.

## 1. Cấu trúc Phần A

- **[Phần I: Phân tích Thống kê Khám phá (EDA)](./01_EDA_tabular.ipynb):** Khám phá tập gốc `1,670,214 × 37`, kiểm định phân phối chuẩn (`D'Agostino-Pearson`), tương quan đa biến (`Pearson` / `Spearman`), phân tích thiếu tường minh & thiếu ẩn (`missingno`, `Little's MCAR Test`, `365243.0`, `-1`), khảo sát đặc trưng theo trạng thái và chốt định nghĩa bài toán nhị phân.
- **[Phần II: Pipeline Tiền xử lý & Đánh giá Định lượng](./02_preprocessing_tabular.ipynb):** Làm sạch & tách `Train / Test` hai tầng chống rò rỉ dữ liệu, điền khuyết (`10%` MCAR RMSE), phát hiện ngoại lai (`Jaccard` & `KS test`), chuẩn hóa (`Levene's test` & `Violin plot`), mã hóa biến phân loại (`5-fold OOF Target Encoding`, `Binary`, `Frequency` + `VIF`), chọn lọc & giảm chiều 3 tầng (`5-fold CV F1-macro`, `PCA`, `t-SNE`), xử lý mất cân bằng lớp (`SMOTE`, `ADASYN`, `Under-sampling`) và triển khai **Chunk-based** trên toàn bộ `1,327,459` bản ghi.

## 2. Nguồn dữ liệu

- **Tập dữ liệu:** [Home Credit Default Risk (`previous_application.csv`) — Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data)
