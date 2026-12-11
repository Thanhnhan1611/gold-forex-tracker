# Gold & Forex Tracker

Ứng dụng Python theo dõi tỷ giá ngoại tệ và giá vàng, lưu trữ dữ liệu bằng SQLite, xử lý bằng Pandas và trực quan hóa với Streamlit.

> **Trạng thái:** Repository đã được khởi tạo cấu trúc nền tảng. Các module nghiệp vụ sẽ được triển khai sau khi nhóm thống nhất và xác minh nguồn dữ liệu.

## Mục tiêu

- Thu thập tỷ giá ngoại tệ và giá vàng từ nguồn công khai có thể kiểm chứng.
- Lưu lịch sử dữ liệu trong SQLite.
- Làm sạch, lọc và phân tích dữ liệu bằng Pandas.
- Trực quan hóa biến động bằng Matplotlib/Streamlit.
- Cung cấp dashboard và chức năng quản lý dữ liệu.

## Công nghệ dự kiến

- Python
- Requests, BeautifulSoup4
- Pandas
- SQLite (`sqlite3`)
- Matplotlib
- Streamlit

## Cấu trúc dự án

```text
gold-forex-tracker/
├── app.py
├── crawler.py
├── database.py
├── processor.py
├── seed_data.py
├── data/
├── assets/images/
├── tests/
├── docs/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Cài đặt

Yêu cầu Python 3.10 trở lên.

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Cài thư viện:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Chạy ứng dụng

Sau khi hoàn thành module giao diện:

```bash
streamlit run app.py
```

## Dữ liệu và tính toàn vẹn

- Ghi rõ nguồn và thời điểm thu thập dữ liệu.
- Không trình bày dữ liệu mô phỏng như dữ liệu thị trường thực tế.
- Nếu nguồn không cung cấp dữ liệu lịch sử, chỉ lưu các lần thu thập thực tế và ghi nhận giới hạn đó.
- Không commit API key, mật khẩu hoặc dữ liệu nhạy cảm.

## Kiểm thử

```bash
python -m pytest
```

## Đóng góp

Nhóm phát triển nên làm việc trên các nhánh tính năng riêng, kiểm tra thay đổi trước khi merge vào `main`.

## Nhóm thực hiện

Đồ án cuối kỳ môn COMP1804 – Python.

- Database & Integration
- Data Engineering & Processing
- Streamlit & Visualization

Tên thành viên và phân công chính thức sẽ được cập nhật theo thống nhất của nhóm.
