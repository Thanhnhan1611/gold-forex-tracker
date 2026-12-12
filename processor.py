"""Data preparation and analytics for the Gold & Forex Tracker."""

import pandas as pd


def prepare_market_data(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize columns and types without inventing or imputing observations."""
    if data is None or data.empty:
        return pd.DataFrame(
            columns=[
                "id", "asset_type", "symbol", "name", "price", "unit",
                "currency", "source", "observed_at", "note",
            ]
        )
    result = data.copy()
    if "observed_at" in result.columns:
        result["observed_at"] = pd.to_datetime(
            result["observed_at"], errors="coerce"
        )
    if "price" in result.columns:
        result["price"] = pd.to_numeric(result["price"], errors="coerce")
    if "asset_type" in result.columns:
        result["asset_type"] = result["asset_type"].astype(str).str.upper()
    if "symbol" in result.columns:
        result["symbol"] = result["symbol"].astype(str).str.upper()
    result = result.dropna(subset=["price", "observed_at"])
    result = result[result["price"] > 0]
    return result.sort_values("observed_at")


def filter_market_data(
    data: pd.DataFrame,
    asset_type: str = "ALL",
    symbol: str = "ALL",
    start_date=None,
    end_date=None,
) -> pd.DataFrame:
    """Filter a prepared DataFrame by asset, symbol, and date."""
    result = prepare_market_data(data)
    if result.empty:
        return result
    if asset_type != "ALL":
        result = result[result["asset_type"] == asset_type]
    if symbol != "ALL":
        result = result[result["symbol"] == symbol]
    if start_date is not None:
        result = result[result["observed_at"].dt.date >= start_date]
    if end_date is not None:
        result = result[result["observed_at"].dt.date <= end_date]
    return result


def calculate_summary(data: pd.DataFrame) -> dict:
    """Calculate descriptive statistics for observed prices."""
    clean = prepare_market_data(data)
    if clean.empty:
        return {
            "count": 0, "latest": None, "minimum": None,
            "maximum": None, "average": None, "change": None,
            "change_pct": None,
        }
    chronological = clean.sort_values("observed_at")
    first = float(chronological.iloc[0]["price"])
    latest = float(chronological.iloc[-1]["price"])
    change = latest - first
    return {
        "count": int(len(clean)),
        "latest": latest,
        "minimum": float(clean["price"].min()),
        "maximum": float(clean["price"].max()),
        "average": float(clean["price"].mean()),
        "change": change,
        "change_pct": (change / first * 100) if first else None,
    }


def latest_by_symbol(data: pd.DataFrame) -> pd.DataFrame:
    """Return the latest recorded observation for each asset symbol."""
    clean = prepare_market_data(data)
    if clean.empty:
        return clean
    return (
        clean.sort_values("observed_at")
        .groupby(["asset_type", "symbol"], as_index=False)
        .tail(1)
        .sort_values(["asset_type", "symbol"])
    )
