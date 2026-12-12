"""Gold & Forex Tracker — Streamlit market dashboard.

Presentation layer only: persistence is delegated to database.py and
analytics/normalization to processor.py.
"""

from datetime import date, datetime, time, timedelta
import io

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import database
import processor

st.set_page_config(
    page_title="Gold & Forex | Market Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Design system ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700;800&display=swap');
    :root { --bg:#080d18; --panel:#101827; --panel2:#131f31; --line:#233149;
            --muted:#8b9bb4; --text:#edf3ff; --cyan:#46d9e8; --green:#22c993;
            --red:#ff6b7d; --gold:#f5c56b; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background: radial-gradient(ellipse at 80% -15%, #172a43 0%, #080d18 46%); color:var(--text); }
    [data-testid="stHeader"] { background:rgba(8,13,24,.82); }
    [data-testid="stSidebar"] { background:#0b1321; border-right:1px solid var(--line); }
    [data-testid="stSidebar"] * { color:#dce7f8; }
    .block-container { padding-top:1.65rem; padding-bottom:3rem; max-width:1500px; }
    h1,h2,h3 { color:var(--text)!important; letter-spacing:-.035em; }
    h1 { font-weight:800!important; }
    p, label, .stCaption { color:#aab8cd; }
    [data-testid="stMetric"] { background:linear-gradient(145deg,#142238,#101827);
      border:1px solid #263750; padding:17px 19px; border-radius:15px; }
    [data-testid="stMetricLabel"] { color:#9bacc4!important; }
    [data-testid="stMetricValue"] { color:#f4f7ff!important; font-family:'DM Mono',monospace; }
    [data-testid="stMetricDelta"] { font-family:'DM Mono',monospace; }
    [data-testid="stVerticalBlockBorderWrapper"] { border-color:#263750!important; border-radius:16px; }
    div[data-testid="stForm"], div[data-testid="stDataFrame"] { border:1px solid #263750; border-radius:13px; }
    .hero { background:linear-gradient(115deg,rgba(21,43,68,.98),rgba(13,25,42,.94));
      border:1px solid #2a4561; border-radius:20px; padding:25px 28px; margin:4px 0 22px; }
    .eyebrow { color:var(--cyan); text-transform:uppercase; letter-spacing:.16em;
      font-size:.72rem; font-weight:700; }
    .hero-title { font-size:2rem; line-height:1.15; color:#f4f8ff; font-weight:800; margin:8px 0 7px; }
    .hero-sub { color:#9fb2cc; font-size:.94rem; }
    .section-kicker { color:var(--cyan); font-size:.72rem; font-weight:700; letter-spacing:.14em; text-transform:uppercase; }
    .panel-title { font-size:1.08rem; color:#eff5ff; font-weight:700; margin:.25rem 0 .8rem; }
    .pill { display:inline-block; border:1px solid #29415d; background:#13243a; color:#a9c5dc;
      padding:5px 10px; border-radius:99px; font-size:.75rem; margin-right:5px; }
    .empty { background:#101a2a; border:1px dashed #334760; padding:26px; border-radius:15px;
      color:#a9b8cc; text-align:center; }
    .mono { font-family:'DM Mono',monospace; }
    div.stButton > button, div.stDownloadButton > button { border-radius:10px; font-weight:700; }
    div.stButton > button[kind="primary"] { background:#13a9b7; border:0; color:#06131b; }
    [data-testid="stTabs"] button { font-weight:700; }
    hr { border-color:#263750!important; }
    </style>
    """,
    unsafe_allow_html=True,
)

database.initialize_database()


@st.cache_data(ttl=30, show_spinner=False)
def load_data():
    raw = database.get_market_data()
    return processor.prepare_market_data(raw)


def money(value, currency="VND"):
    if value is None or pd.isna(value):
        return "—"
    if currency == "VND":
        return f"{value:,.0f} ₫"
    return f"{value:,.4f} {currency}"


def chart_layout(fig, height=390):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#aebdd1", size=11),
        margin=dict(l=8, r=12, t=28, b=8),
        legend=dict(orientation="h", y=1.12, x=0, font=dict(color="#c4d2e5")),
        xaxis=dict(showgrid=False, linecolor="#293951", tickfont=dict(color="#91a2ba")),
        yaxis=dict(gridcolor="#233149", zeroline=False, tickfont=dict(color="#91a2ba"),
                   tickformat=",.2f"),
        hovermode="x unified",
    )
    return fig


def show_empty(message="Chưa có dữ liệu trong khoảng thời gian này."):
    st.markdown(f'<div class="empty">◌<br><br>{message}<br><br>'
                'Hãy đồng bộ dữ liệu từ bộ thu thập hoặc thêm bản ghi có nguồn rõ ràng.</div>',
                unsafe_allow_html=True)


def market_table(data):
    if data.empty:
        show_empty()
        return
    view = data.copy()
    view["Thời điểm"] = view["observed_at"].dt.strftime("%d/%m/%Y %H:%M")
    view = view.rename(columns={
        "asset_type": "Loại", "symbol": "Mã", "name": "Tài sản",
        "price": "Giá", "unit": "Đơn vị", "currency": "Tiền tệ",
        "source": "Nguồn", "note": "Ghi chú",
    })
    columns = ["Thời điểm", "Loại", "Mã", "Tài sản", "Giá", "Đơn vị",
               "Tiền tệ", "Nguồn", "note"]
    columns = [c for c in columns if c in view.columns]
    st.dataframe(view[columns], use_container_width=True, hide_index=True)


def price_chart(data, title="Diễn biến giá"):
    if data.empty:
        show_empty()
        return
    plot_data = data.sort_values("observed_at").copy()
    plot_data["series"] = plot_data["symbol"] + " · " + plot_data["currency"]
    fig = px.line(
        plot_data, x="observed_at", y="price", color="series",
        markers=True, custom_data=["name", "source"],
    )
    fig.update_traces(
        line=dict(width=2.5), marker=dict(size=5),
        hovertemplate="<b>%{customdata[0]}</b><br>%{x|%d/%m/%Y %H:%M}"
                      "<br>Giá: %{y:,.4f}<br>Nguồn: %{customdata[1]}<extra></extra>",
    )
    fig.update_layout(title=dict(text=title, font=dict(size=15, color="#eaf2ff")))
    st.plotly_chart(chart_layout(fig), use_container_width=True)


def sidebar_controls(data):
    with st.sidebar:
        st.markdown("## ◈ MARKET PULSE")
        st.caption("GOLD & FOREX TRACKER")
        st.markdown("---")
        page = st.radio(
            "WORKSPACE",
            ["Tổng quan", "Thị trường", "Phân tích", "Dữ liệu"],
            label_visibility="visible",
        )
        st.markdown("---")
        st.markdown("**BỘ LỌC THỊ TRƯỜNG**")
        asset_options = ["ALL", "GOLD", "FX"]
        asset = st.selectbox("Nhóm tài sản", asset_options, format_func=lambda x: {
            "ALL": "Tất cả tài sản", "GOLD": "Vàng", "FX": "Ngoại tệ"
        }[x])
        symbols = ["ALL"] + database.get_distinct_symbols(
            None if asset == "ALL" else asset
        )
        symbol = st.selectbox("Mã tài sản", symbols)
        period = st.selectbox(
            "Khoảng thời gian", ["7 ngày", "30 ngày", "90 ngày", "1 năm", "Tất cả"]
        )
        st.markdown("---")
        st.caption("DỮ LIỆU & TÍNH TOÀN VẸN")
        st.markdown(
            '<span class="pill">SQLite</span><span class="pill">Pandas</span>'
            '<span class="pill">Plotly</span>', unsafe_allow_html=True
        )
        st.caption("Chỉ hiển thị các quan sát đã được lưu. Không tự tạo giá thị trường.")
    if period == "Tất cả":
        start = None
    else:
        days = {"7 ngày": 7, "30 ngày": 30, "90 ngày": 90, "1 năm": 365}[period]
        start = date.today() - timedelta(days=days)
    filtered = processor.filter_market_data(
        data, asset_type=asset, symbol=symbol, start_date=start, end_date=date.today()
    )
    return page, filtered, asset, symbol, period


def render_overview(data):
    st.markdown(
        '<div class="hero"><div class="eyebrow">MARKET INTELLIGENCE · WORKSPACE</div>'
        '<div class="hero-title">Gold & Forex Tracker</div>'
        '<div class="hero-sub">Theo dõi biến động vàng và tỷ giá ngoại tệ — '
        'tập trung dữ liệu, phân tích và ra quyết định.</div></div>',
        unsafe_allow_html=True,
    )
    if data.empty:
        show_empty("Dashboard đã sẵn sàng, nhưng cơ sở dữ liệu chưa có quan sát thị trường.")
        st.info("Sau khi nhóm tích hợp crawler, dữ liệu được lưu vào SQLite sẽ tự động xuất hiện tại đây.")
        return

    latest = processor.latest_by_symbol(data)
    gold = latest[latest["asset_type"] == "GOLD"]
    fx = latest[latest["asset_type"] == "FX"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("TÀI SẢN ĐANG THEO DÕI", f"{len(latest):,}")
    c2.metric("QUAN SÁT TRONG BỘ LỌC", f"{len(data):,}")
    c3.metric("NHÓM VÀNG", f"{len(gold):,}")
    c4.metric("CẶP NGOẠI TỆ", f"{len(fx):,}")
    st.markdown("### Bảng giá mới nhất")
    display = latest.copy()
    display["Giá mới nhất"] = display.apply(
        lambda r: money(r["price"], r.get("currency", "VND")), axis=1
    )
    display["Cập nhật"] = display["observed_at"].dt.strftime("%d/%m/%Y %H:%M")
    st.dataframe(
        display[["asset_type", "symbol", "name", "Giá mới nhất", "unit", "Cập nhật", "source"]]
        .rename(columns={"asset_type":"Nhóm","symbol":"Mã","name":"Tài sản",
                         "unit":"Đơn vị","source":"Nguồn"}),
        use_container_width=True, hide_index=True,
    )
    st.markdown("### Diễn biến thị trường")
    price_chart(data, "Lịch sử giá theo mã tài sản")
    st.caption("Lưu ý: giá giữa các loại tài sản/đơn vị tiền tệ khác nhau không nên so sánh trực tiếp trên cùng một thang đo.")


def render_market(data):
    st.markdown("## Thị trường")
    st.caption("Bảng quan sát thị trường và diễn biến theo từng tài sản.")
    if data.empty:
        show_empty()
        return
    symbols = sorted(data["symbol"].dropna().unique().tolist())
    chosen = st.multiselect("Chọn mã để hiển thị biểu đồ", symbols, default=symbols[:3])
    chart_data = data[data["symbol"].isin(chosen)] if chosen else data.iloc[0:0]
    price_chart(chart_data, "Biểu đồ giá lịch sử")
    st.markdown("### Các quan sát gần nhất")
    market_table(data.sort_values("observed_at", ascending=False).head(100))


def render_analysis(data):
    st.markdown("## Phân tích & thống kê")
    st.caption("Các chỉ số được tính từ dữ liệu thực tế hiện có trong bộ lọc.")
    if data.empty:
        show_empty()
        return
    symbols = sorted(data["symbol"].dropna().unique().tolist())
    selected = st.selectbox("Tài sản cần phân tích", symbols)
    item = data[data["symbol"] == selected].sort_values("observed_at")
    stats = processor.calculate_summary(item)
    a, b, c, d = st.columns(4)
    a.metric("Giá mới nhất", money(stats["latest"], str(item.iloc[-1]["currency"])))
    b.metric("Giá cao nhất", money(stats["maximum"], str(item.iloc[-1]["currency"])))
    c.metric("Giá thấp nhất", money(stats["minimum"], str(item.iloc[-1]["currency"])))
    d.metric("Giá trung bình", money(stats["average"], str(item.iloc[-1]["currency"])))
    delta = stats["change"]
    pct = stats["change_pct"]
    st.metric(
        "Thay đổi trong khoảng lọc",
        money(delta, str(item.iloc[-1]["currency"])),
        f"{pct:+.2f}%" if pct is not None else None,
    )
    price_chart(item, f"Lịch sử {selected}")
    left, right = st.columns(2)
    with left:
        st.markdown("**Tóm tắt thống kê**")
        summary = pd.DataFrame({
            "Chỉ số": ["Số quan sát", "Giá đầu kỳ", "Giá cuối kỳ", "Biến động tuyệt đối", "Biến động (%)"],
            "Giá trị": [
                stats["count"], item.iloc[0]["price"], item.iloc[-1]["price"],
                stats["change"], stats["change_pct"],
            ],
        })
        st.dataframe(summary, use_container_width=True, hide_index=True)
    with right:
        st.markdown("**Phân phối giá quan sát**")
        fig = px.histogram(item, x="price", nbins=20)
        fig.update_traces(marker_color="#46d9e8", opacity=.85)
        st.plotly_chart(chart_layout(fig, 280), use_container_width=True)


def render_data_page(data):
    st.markdown("## Trung tâm dữ liệu")
    st.caption("Tìm kiếm, thêm, chỉnh sửa, xóa và xuất dữ liệu quan sát.")
    search = st.text_input("Tìm theo mã, tên tài sản hoặc nguồn", placeholder="Ví dụ: XAU, USD, SJC...")
    view = data.copy()
    if search:
        mask = (
            view["symbol"].astype(str).str.contains(search, case=False, na=False)
            | view["name"].astype(str).str.contains(search, case=False, na=False)
            | view["source"].astype(str).str.contains(search, case=False, na=False)
        )
        view = view[mask]
    market_table(view.sort_values("observed_at", ascending=False))
    st.download_button(
        "↓  Xuất CSV dữ liệu đang lọc",
        data=view.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"gold_forex_export_{date.today().isoformat()}.csv",
        mime="text/csv",
        disabled=view.empty,
        use_container_width=False,
    )
    st.markdown("---")
    add_tab, edit_tab, delete_tab, import_tab = st.tabs(
        ["＋ Thêm quan sát", "✎ Chỉnh sửa", "⌫ Xóa bản ghi", "⇧ Nhập CSV"]
    )
    with add_tab:
        with st.form("add_record_form", clear_on_submit=True):
            st.markdown("**Thêm dữ liệu có nguồn xác định**")
            col1, col2, col3 = st.columns(3)
            asset_type = col1.selectbox("Nhóm tài sản", ["GOLD", "FX"])
            symbol = col2.text_input("Mã tài sản *", placeholder="XAU_SJC / USD_VND")
            name = col3.text_input("Tên tài sản *", placeholder="Vàng miếng SJC / USD/VND")
            col4, col5, col6 = st.columns(3)
            price = col4.number_input("Giá *", min_value=0.000001, value=1.0, format="%.6f")
            unit = col5.text_input("Đơn vị", placeholder="lượng / 1 USD")
            currency = col6.selectbox("Đồng tiền", ["VND", "USD", "EUR", "JPY", "CNY", "GBP", "SGD"])
            source = st.text_input("Nguồn dữ liệu *", placeholder="Tên website/API hoặc nhập thủ công")
            observed_date = st.date_input("Ngày quan sát", value=date.today())
            observed_time = st.time_input("Giờ quan sát", value=datetime.now().time().replace(second=0, microsecond=0))
            observed = datetime.combine(observed_date, observed_time)
            note = st.text_input("Ghi chú", placeholder="Ví dụ: giá mua vào / bán ra")
            submitted = st.form_submit_button("Lưu quan sát", type="primary", use_container_width=True)
            if submitted:
                try:
                    database.add_market_data(
                        asset_type, symbol, name, price, unit, currency,
                        source, observed.isoformat(timespec="minutes"), note
                    )
                    st.cache_data.clear()
                    st.success("Đã lưu quan sát vào SQLite.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Không thể lưu dữ liệu: {exc}")
    with edit_tab:
        if data.empty:
            st.info("Chưa có bản ghi để chỉnh sửa.")
        else:
            ids = data["id"].astype(int).tolist()
            record_id = st.selectbox("Chọn ID bản ghi", ids)
            row = data[data["id"] == record_id].iloc[0]
            with st.form("edit_record_form"):
                e1, e2, e3 = st.columns(3)
                e_type = e1.selectbox("Nhóm", ["GOLD", "FX"], index=0 if row["asset_type"] == "GOLD" else 1)
                e_symbol = e2.text_input("Mã", value=str(row["symbol"]))
                e_name = e3.text_input("Tên", value=str(row["name"]))
                e4, e5, e6 = st.columns(3)
                e_price = e4.number_input("Giá", min_value=0.000001, value=float(row["price"]), format="%.6f")
                e_unit = e5.text_input("Đơn vị", value=str(row.get("unit", "")))
                currencies = ["VND", "USD", "EUR", "JPY", "CNY", "GBP", "SGD"]
                current_currency = str(row.get("currency", "VND"))
                e_currency = e6.selectbox("Đồng tiền", currencies, index=currencies.index(current_currency) if current_currency in currencies else 0)
                e_source = st.text_input("Nguồn", value=str(row["source"]))
                current_dt = row["observed_at"].to_pydatetime()
                e_observed_date = st.date_input("Ngày", value=current_dt.date())
                e_observed_time = st.time_input("Giờ", value=current_dt.time().replace(second=0, microsecond=0))
                e_observed = datetime.combine(e_observed_date, e_observed_time)
                e_note = st.text_input("Ghi chú", value=str(row.get("note", "")))
                update = st.form_submit_button("Cập nhật bản ghi", type="primary")
                if update:
                    try:
                        database.update_market_data(
                            int(record_id), asset_type=e_type, symbol=e_symbol,
                            name=e_name, price=e_price, unit=e_unit,
                            currency=e_currency, source=e_source,
                            observed_at=e_observed.isoformat(timespec="minutes"), note=e_note
                        )
                        st.cache_data.clear()
                        st.success("Đã cập nhật bản ghi.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Không thể cập nhật: {exc}")
    with delete_tab:
        if data.empty:
            st.info("Chưa có bản ghi để xóa.")
        else:
            delete_id = st.selectbox("ID cần xóa", data["id"].astype(int).tolist(), key="delete_id")
            confirm = st.checkbox("Tôi xác nhận muốn xóa vĩnh viễn bản ghi này.")
            if st.button("Xóa bản ghi", type="primary", disabled=not confirm):
                try:
                    database.delete_market_data(int(delete_id))
                    st.cache_data.clear()
                    st.success(f"Đã xóa bản ghi #{delete_id}.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Không thể xóa: {exc}")
    with import_tab:
        st.caption("CSV cần có các cột: asset_type, symbol, name, price, unit, currency, source, observed_at, note.")
        uploaded = st.file_uploader("Chọn tệp CSV", type=["csv"])
        if uploaded is not None:
            try:
                incoming = pd.read_csv(uploaded)
                st.dataframe(incoming.head(10), use_container_width=True)
                required = {"asset_type", "symbol", "name", "price", "source", "observed_at"}
                missing = required - set(incoming.columns)
                if missing:
                    st.error("Thiếu cột bắt buộc: " + ", ".join(sorted(missing)))
                elif st.button("Nhập các dòng hợp lệ", type="primary"):
                    count = 0
                    for _, record in incoming.iterrows():
                        database.add_market_data(
                            str(record["asset_type"]), str(record["symbol"]),
                            str(record["name"]), float(record["price"]),
                            str(record.get("unit", "")), str(record.get("currency", "VND")),
                            str(record["source"]), str(record["observed_at"]),
                            str(record.get("note", "")),
                        )
                        count += 1
                    st.cache_data.clear()
                    st.success(f"Đã nhập {count} bản ghi.")
                    st.rerun()
            except Exception as exc:
                st.error(f"Không thể đọc/nhập CSV: {exc}")


try:
    all_data = load_data()
    page, filtered_data, selected_asset, selected_symbol, selected_period = sidebar_controls(all_data)
    top_left, top_right = st.columns([5, 1])
    with top_left:
        st.markdown('<span class="section-kicker">YOUR MARKET WORKSPACE</span>', unsafe_allow_html=True)
    with top_right:
        st.caption(f"● LOCAL DATABASE · {database.get_record_count()} RECORDS")
    if page == "Tổng quan":
        render_overview(filtered_data)
    elif page == "Thị trường":
        render_market(filtered_data)
    elif page == "Phân tích":
        render_analysis(filtered_data)
    else:
        render_data_page(filtered_data)
    st.markdown("---")
    st.caption(
        "Gold & Forex Tracker · COMP1804 Python · "
        "Giá trị hiển thị phụ thuộc dữ liệu đã thu thập/lưu trữ; "
        "không phải khuyến nghị đầu tư."
    )
except Exception as exc:
    st.error("Không thể tải dashboard.")
    st.exception(exc)
