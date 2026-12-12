# Gold & Forex Tracker

Ứng dụng Python theo dõi giá vàng và tỷ giá ngoại tệ, lưu trữ quan sát thị trường bằng SQLite, xử lý bằng Pandas và trực quan hóa bằng Streamlit + Plotly.

## Trạng thái triển khai

- **Dashboard (Nhân):** giao diện dark-finance, tổng quan, bảng giá, biểu đồ lịch sử, thống kê, lọc dữ liệu, CRUD và xuất CSV.
- **Database layer:** SQLite repository với bảng `market_data`, CRUD và truy vấn theo nhóm tài sản/mã/thời gian.
- **Processing layer:** chuẩn hóa kiểu dữ liệu, lọc và tính thống kê mô tả.
- **Crawler:** cần được hoàn thiện/tích hợp theo nguồn dữ liệu được nhóm xác minh.

## Công nghệ

Python 3.10+, Streamlit, Pandas, Plotly, SQLite, Requests, BeautifulSoup4, Pytest.

## Cài đặt

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Cài dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Chạy ứng dụng

```bash
streamlit run app.py
```

Mở URL local mà Streamlit in ra trong terminal (thường là `http://localhost:8501`).

## Chạy kiểm thử

```bash
python -m pytest -q
```

## Data contract — giao diện tích hợp giữa các thành viên

Mọi quan sát được lưu trong bảng `market_data` với các trường:

| Trường | Ý nghĩa |
|---|---|
| `id` | Khóa chính tự tăng |
| `asset_type` | `GOLD` hoặc `FX` |
| `symbol` | Mã chuẩn, ví dụ `XAU_SJC`, `USD_VND` |
| `name` | Tên hiển thị |
| `price` | Giá trị số dương |
| `unit` | Đơn vị niêm yết |
| `currency` | Đồng tiền định giá |
| `source` | Nguồn dữ liệu bắt buộc |
| `observed_at` | Thời điểm quan sát dạng ISO-8601 |
| `note` | Ghi chú tùy chọn |

### Hàm giao tiếp chính

- `database.initialize_database()`
- `database.get_market_data(asset_type=None, symbol=None, start_date=None, end_date=None, limit=None)`
- `database.add_market_data(asset_type, symbol, name, price, unit, currency, source, observed_at, note="")`
- `database.update_market_data(record_id, **fields)`
- `database.delete_market_data(record_id)`
- `processor.prepare_market_data(data)`
- `processor.filter_market_data(data, asset_type="ALL", symbol="ALL", start_date=None, end_date=None)`
- `processor.calculate_summary(data)`
- `processor.latest_by_symbol(data)`

**Lưu ý tích hợp:** thành viên crawler/processor cần ghi dữ liệu vào đúng schema hoặc gọi `database.add_market_data()`. Không viết SQL trong `app.py`.

## Tính toàn vẹn dữ liệu

- Không tạo dữ liệu giả để hiển thị như giá thị trường thực.
- Mỗi quan sát cần lưu nguồn và thời điểm thu thập.
- Nếu nguồn chỉ cung cấp giá hiện tại, lịch sử chỉ phản ánh các lần thu thập thực tế.
- Bản ghi nhập thủ công phải ghi rõ nguồn/ghi chú để phân biệt với dữ liệu crawler.
- Không commit API key, mật khẩu hoặc tệp database chứa dữ liệu cá nhân.

## Cấu trúc

```text
gold-forex-tracker/
├── app.py
├── crawler.py
├── database.py
├── processor.py
├── seed_data.py
├── data/
├── tests/
├── requirements.txt
└── README.md
```

## Đồ án

Đồ án cuối kỳ môn COMP1804 – Python.
