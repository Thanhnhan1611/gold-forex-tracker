"""Tests for the SQLite data access layer."""

import database


def test_market_data_crud_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "test.db")
    database.initialize_database()

    record_id = database.add_market_data(
        "FX", "USD_VND", "USD/VND", 25450, "1 USD", "VND",
        "Unit test fixture", "2026-12-12T09:00", "test only",
    )
    frame = database.get_market_data()
    assert len(frame) == 1
    assert frame.iloc[0]["symbol"] == "USD_VND"

    database.update_market_data(record_id, price=25500, note="updated")
    updated = database.get_market_data()
    assert float(updated.iloc[0]["price"]) == 25500
    assert updated.iloc[0]["note"] == "updated"

    database.delete_market_data(record_id)
    assert database.get_record_count() == 0


def test_reject_invalid_price(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "test.db")
    database.initialize_database()
    try:
        database.add_market_data(
            "GOLD", "XAU", "Gold", -1, "tael", "VND",
            "Unit test fixture", "2026-12-12T09:00",
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Negative prices must be rejected.")
