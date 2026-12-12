"""Tests for data processing and market statistics."""

import pandas as pd

import processor


def sample_data():
    return pd.DataFrame([
        {"id": 1, "asset_type": "FX", "symbol": "USD_VND", "name": "USD/VND",
         "price": 25000, "currency": "VND", "source": "test",
         "observed_at": "2026-12-10T09:00"},
        {"id": 2, "asset_type": "FX", "symbol": "USD_VND", "name": "USD/VND",
         "price": 25500, "currency": "VND", "source": "test",
         "observed_at": "2026-12-11T09:00"},
    ])


def test_prepare_market_data_parses_dates_and_prices():
    result = processor.prepare_market_data(sample_data())
    assert len(result) == 2
    assert pd.api.types.is_datetime64_any_dtype(result["observed_at"])
    assert result.iloc[-1]["price"] == 25500


def test_calculate_summary():
    result = processor.calculate_summary(sample_data())
    assert result["count"] == 2
    assert result["latest"] == 25500
    assert result["minimum"] == 25000
    assert result["maximum"] == 25500
    assert result["change"] == 500
    assert result["change_pct"] == 2


def test_empty_summary():
    result = processor.calculate_summary(pd.DataFrame())
    assert result["count"] == 0
    assert result["latest"] is None
