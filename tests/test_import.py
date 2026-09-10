import csv
import importlib.util
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest
import yaml


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "import.py"
SPEC = importlib.util.spec_from_file_location("portfolio_import", SCRIPT)
importer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(importer)


def run_import(tmp_path, rows, profile_name="kiwoom", omit_currency=False):
    profile = importer.load_profile(profile_name)
    fields = [field for field in profile["columns"] if not (omit_currency and field == "currency")]
    source = tmp_path / "trades.csv"
    with source.open("w", encoding=profile["encoding"], newline="") as stream:
        writer = csv.writer(stream, delimiter=profile["delimiter"])
        writer.writerow([profile["columns"][field] for field in fields])
        for row in rows:
            values = dict(date="2026-09-01", ticker="AAPL", name="Apple", side="매수",
                          quantity="10", price="220", fee="1", currency="USD")
            values.update(row)
            writer.writerow([values.get(field, "") for field in fields])
    destination = tmp_path / "output" / "holdings.yaml"
    holdings = importer.import_csv(source, profile, destination)
    assert yaml.safe_load(destination.read_text(encoding="utf-8")) == holdings
    assert destination.read_text(encoding="utf-8").startswith(importer.OUTPUT_COMMENT)
    assert datetime.fromisoformat(holdings["updated"]).utcoffset().total_seconds() == 0
    assert set(holdings) == {"updated", "base_currency", "positions", "transactions"}
    return holdings


def test_weighted_average_buys(tmp_path):
    holdings = run_import(tmp_path, [{}, {"quantity": "20", "price": "250", "fee": "2"}])
    assert holdings["positions"] == [{
        "ticker": "AAPL", "name": "Apple", "market": "", "currency": "USD",
        "quantity": 30.0, "avg_price": 240.0, "cost": 7203.0,
    }]


def test_sell_preserves_average_and_reduces_cost(tmp_path):
    holdings = run_import(tmp_path, [{}, {"quantity": "20", "price": "250", "fee": "2"},
                                     {"side": "매도", "quantity": "12", "price": "300", "fee": "5"}])
    position = holdings["positions"][0]
    assert position["quantity"] == 18
    assert position["avg_price"] == 240
    assert position["cost"] == pytest.approx(4321.8)
    assert len(holdings["transactions"]) == 3


@pytest.mark.parametrize("profile_name,side", [("kiwoom", "매수"), ("toss", "구매")])
def test_normalization(tmp_path, profile_name, side):
    holdings = run_import(tmp_path, [{"date": "20260901", "ticker": "005930", "side": side,
                                     "quantity": " 1,000 ", "price": " 70,000원 ",
                                     "fee": "1,000원", "currency": "KRW"}], profile_name)
    assert holdings["transactions"] == [{
        "date": "2026-09-01", "ticker": "005930", "side": "buy",
        "quantity": 1000.0, "price": 70000.0, "fee": 1000.0, "currency": "KRW",
    }]


@pytest.mark.parametrize("omit_currency", [True, False])
def test_default_currency(tmp_path, omit_currency):
    holdings = run_import(tmp_path, [{"currency": "", "fee": ""}], omit_currency=omit_currency)
    assert holdings["positions"][0]["currency"] == "KRW"
    assert holdings["transactions"][0]["currency"] == "KRW"
    assert holdings["transactions"][0]["fee"] == 0


def test_closed_position_keeps_ledger(tmp_path):
    holdings = run_import(tmp_path, [{}, {"side": "매도"}])
    assert holdings["positions"] == []
    assert len(holdings["transactions"]) == 2


def test_reverse_dates_and_repurchase(tmp_path):
    holdings = run_import(tmp_path, [
        {"date": "2026-09-03", "quantity": "2", "price": "300"},
        {"date": "2026-09-02", "side": "매도"}, {},
    ])
    assert holdings["positions"][0]["quantity"] == 2
    assert holdings["positions"][0]["avg_price"] == 300
    assert holdings["positions"][0]["cost"] == 601
    assert [row["date"] for row in holdings["transactions"]] == [
        "2026-09-01", "2026-09-02", "2026-09-03",
    ]


@pytest.mark.parametrize("row,message", [
    ({"side": "이체"}, "Unknown side"),
    ({"price": "nan"}, "Invalid price"),
    ({"quantity": "-1"}, "Invalid quantity"),
    ({"side": "매도"}, "Sell exceeds holdings"),
    ({"currency": "KRW"}, "Mixed currencies"),
])
def test_invalid_transactions_do_not_write(tmp_path, row, message):
    rows = [{}, row] if message == "Mixed currencies" else [row]
    with pytest.raises(ValueError, match=message):
        run_import(tmp_path, rows)
    assert not (tmp_path / "output" / "holdings.yaml").exists()


def test_cli(tmp_path):
    run_import(tmp_path, [{}])
    destination = tmp_path / "cli" / "holdings.yaml"
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path / "trades.csv"),
         "--profile", "kiwoom", "--out", str(destination)],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert yaml.safe_load(destination.read_text(encoding="utf-8"))["positions"][0]["cost"] == 2201
