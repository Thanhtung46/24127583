# Đồ án Tiền xử lý Dữ liệu (Data Preprocessing)

## 1. Thông tin sinh viên
- **Họ và tên:** `<Điền họ tên>`
- **MSSV:** `24127583`
- **Môn học:** Khai thác Dữ liệu và Ứng dụng (Data Mining and Applications)
- **Link Jupyter Book (GitHub Pages):** https://thanhtung46.github.io/24127583/

---

## 2. Mô tả tập dữ liệu
- **Phần (a) — Dữ liệu dạng bảng (Tabular Data):**
  - Tên tập dữ liệu: `previous_application.csv` (*Home Credit Default Risk*)
  - Nguồn (Kaggle / Hugging Face): [Home Credit Default Risk — Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk/data)
  - Mô tả ngắn: Gồm `1,670,214` bản ghi gốc × `37` thuộc tính (kết hợp cả thuộc tính số và phân loại, 14 cột thiếu $\ge 5\%$). Đồ án lọc bài toán phân loại nhị phân `Approved` (78.10%) vs `Refused` (21.90%) trên `1,327,459` bản ghi (`12` cột thiếu $\ge 5\%$).
- **Phần (b) — Dữ liệu văn bản (Text Data):**
  - Tên tập dữ liệu: `IMDB Dataset of 50K Movie Reviews`
  - Nguồn (Kaggle / Hugging Face): [Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup — Hugging Face](https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup)
  - Mô tả ngắn: `50,000` bài đánh giá phim tiếng Anh cân bằng 2 nhãn (`25,000 positive` / `25,000 negative`), có `58.4%` văn bản chứa thẻ HTML `<br />` và nhiều biến thể từ vựng tự nhiên.

> **Lưu ý:** Dữ liệu thô không được push trực tiếp lên repository. Mã tải và chuẩn bị dữ liệu được tích hợp sẵn trong các notebook tương ứng.

---

## 3. Hướng dẫn cài đặt môi trường & Build Jupyter Book

### Cài đặt môi trường
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Build Jupyter Book cục bộ (Jupyter Book v2 / MyST)
```bash
cd book
../.venv/bin/jupyter-book start        # Xem trước trực tiếp tại http://localhost:3000
../.venv/bin/jupyter-book build --html # Build HTML tĩnh ra book/_build/html
```
Sau khi build thành công, mở `book/_build/html/index.html` hoặc dùng `jupyter-book start` để kiểm tra toàn bộ cuốn book.

---

## 4. Tài nguyên tham khảo
- [Đề bài gốc — Course Lab Book (HCMUS CS)](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)
- `<Thêm tài liệu / bài báo / link dataset khác>`
