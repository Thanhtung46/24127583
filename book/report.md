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

## 2. Tổng hợp kết quả Phần (b)
- So sánh định lượng / Ablation study giữa các kỹ thuật tiền xử lý.
- Phân tích tác động lên không gian đặc trưng và hiệu năng mô hình.

## 3. Kết luận & Bài học rút ra
- Tóm tắt những phát hiện chính và hạn chế cần khắc phục.
