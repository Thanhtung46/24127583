"""Tiện ích tải và chuẩn bị dữ liệu dạng bảng cho Phần (a)."""

import urllib.request
import zipfile
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

RANDOM_STATE: int = 42
RAW_DIR: Path = Path(__file__).resolve().parent.parent / "data" / "raw"
DEFAULT_RAW_PATH: Path = RAW_DIR / "previous_application.csv"
DEFAULT_IMDB_PATH: Path = RAW_DIR / "IMDB Dataset.csv"
IMDB_HF_URL: str = (
    "https://huggingface.co/datasets/Q-b1t/IMDB-Dataset-of-50K-Movie-Reviews-Backup"
    "/resolve/main/archive.zip"
)
BINARY_CLASSES: tuple[str, str] = ("Approved", "Refused")
DAYS_PLACEHOLDER: float = 365243.0


def load_previous_application(
    data_path: Optional[Path | str] = None,
    binary_target: bool = True,
) -> pd.DataFrame:
    """Đọc tập dữ liệu previous_application.csv và lọc nhãn mục tiêu.

    Args:
        data_path: Đường dẫn tới file CSV gốc. Nếu None sẽ dùng đường dẫn mặc định trong `data/raw/`.
        binary_target: Nếu True, chỉ giữ 2 lớp (`Approved`, `Refused`) và tạo cột `TARGET` (0/1).

    Returns:
        DataFrame chứa dữ liệu đã nạp (và đã lọc 2 lớp nếu `binary_target=True`).

    Raises:
        FileNotFoundError: Nếu không tìm thấy file dữ liệu gốc tại `data_path`.
    """
    resolved_path = Path(data_path) if data_path is not None else DEFAULT_RAW_PATH
    if not resolved_path.exists():
        raise FileNotFoundError(
            f"Không tìm thấy dữ liệu tại '{resolved_path}'. "
            "Vui lòng tải `previous_application.csv` từ Kaggle (Home Credit Default Risk) "
            "và đặt vào thư mục `data/raw/`."
        )

    df = pd.read_csv(resolved_path)
    if binary_target:
        # Chỉ giữ 2 lớp phản ánh trực tiếp quyết định thẩm định tín dụng
        df = df[df["NAME_CONTRACT_STATUS"].isin(BINARY_CLASSES)].copy()
        df["TARGET"] = (df["NAME_CONTRACT_STATUS"] == "Refused").astype(int)

    return df


def make_stratified_sample(
    df: pd.DataFrame,
    target_col: str = "NAME_CONTRACT_STATUS",
    n_samples: int = 40_000,
    random_state: int = RANDOM_STATE,
) -> pd.DataFrame:
    """Lấy mẫu phân tầng giữ nguyên tỉ lệ nhãn mục tiêu để chạy các thuật toán phức tạp cao.

    Args:
        df: DataFrame đầu vào.
        target_col: Tên cột nhãn dùng để phân tầng.
        n_samples: Số lượng bản ghi cần lấy mẫu.
        random_state: Seed cố định đảm bảo tái sản xuất.

    Returns:
        DataFrame mẫu đã phân tầng (hoặc bản sao của `df` nếu kích thước nhỏ hơn `n_samples`).
    """
    if len(df) <= n_samples:
        return df.copy()

    sampled_df, _ = train_test_split(
        df,
        train_size=n_samples,
        stratify=df[target_col],
        random_state=random_state,
    )
    return sampled_df.copy()


def replace_days_placeholder(
    df: pd.DataFrame,
    placeholder: float = DAYS_PLACEHOLDER,
    add_flag: bool = False,
) -> pd.DataFrame:
    """Thay thế giá trị placeholder `365243.0` trong các cột `DAYS_*` bằng NaN.

    Args:
        df: DataFrame đầu vào.
        placeholder: Giá trị đặc biệt đại diện cho trạng thái không áp dụng/chưa xác định.
        add_flag: Nếu True, tạo thêm cột cờ nhị phân `<col>_IS_PLACEHOLDER` trước khi thay NaN.

    Returns:
        DataFrame mới với các cột `DAYS_*` đã được làm sạch giá trị placeholder.
    """
    cleaned = df.copy()
    days_cols = [c for c in cleaned.columns if c.startswith("DAYS_")]
    for col in days_cols:
        mask = cleaned[col] == placeholder
        if not mask.any():
            continue
        if add_flag:
            cleaned[f"{col}_IS_PLACEHOLDER"] = mask.astype(int)
        cleaned.loc[mask, col] = np.nan

    return cleaned


def load_imdb_reviews(data_path: Optional[Path | str] = None) -> pd.DataFrame:
    """Đọc tập dữ liệu IMDB 50K Movie Reviews và tự động tải từ Hugging Face nếu chưa có.

    Args:
        data_path: Đường dẫn tới file `IMDB Dataset.csv`. Nếu None dùng mặc định trong `data/raw/`.

    Returns:
        DataFrame gồm cột `review`, `sentiment`, và cột nhị phân `TARGET` (`positive`=1, `negative`=0).
    """
    resolved_path = Path(data_path) if data_path is not None else DEFAULT_IMDB_PATH
    if not resolved_path.exists():
        resolved_path.parent.mkdir(parents=True, exist_ok=True)
        zip_path = resolved_path.parent / "imdb_archive.zip"
        urllib.request.urlretrieve(IMDB_HF_URL, zip_path)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(resolved_path.parent)

    df = pd.read_csv(resolved_path)
    df["TARGET"] = (df["sentiment"] == "positive").astype(int)
    return df
