#!/usr/bin/env python3
"""Import broker CSV transactions into a local portfolio ledger."""

import argparse
import csv
import math
from datetime import datetime, timezone
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_COMMENT = "# 현재가·평가손익은 대시보드/후속에서 처리(네트워크 필요)\n"


def quote_stub(ticker):
    """Reserved for future network-backed quotes; never called during import."""
    return None


def load_profile(name):
    if Path(name).name != name or name in {".", ".."}:
        raise ValueError("Profile must be a simple name")
    with (ROOT / "broker-profiles" / f"{name}.yaml").open(encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def normalize_row(row, profile):
    columns = profile["columns"]
    rules = profile.get("normalize", {})

    def value(field):
        return (row.get(columns.get(field, "")) or "").strip()

    def number(field, optional=False):
        raw = value(field)
        if not raw and optional:
            return 0.0
        for token in rules.get("number_strip", []):
            raw = raw.replace(token, "")
        result = float(raw)
        if not math.isfinite(result) or result < 0:
            raise ValueError(f"Invalid {field}: {raw!r}")
        return result

    date = value("date")
    for date_format in ("%Y-%m-%d", "%Y%m%d", "%Y.%m.%d", "%Y/%m/%d"):
        try:
            date = datetime.strptime(date, date_format).date().isoformat()
            break
        except ValueError:
            pass
    else:
        raise ValueError(f"Invalid date: {date!r}")

    side = rules.get("side", {}).get(value("side"), value("side").lower())
    if side not in {"buy", "sell"}:
        raise ValueError(f"Unknown side: {side!r}")
    ticker = value("ticker")
    if not ticker:
        raise ValueError("Missing ticker")
    quantity = number("quantity")
    if quantity == 0:
        raise ValueError("Quantity must be positive")
    transaction = {
        "date": date,
        "ticker": ticker,
        "side": side,
        "quantity": quantity,
        "price": number("price"),
        "fee": number("fee", optional=True),
        "currency": value("currency") or rules.get("default_currency", "KRW"),
    }
    # Amount is redundant: cost is derived from quantity, price, and fee.
    return transaction, value("name"), value("market")


def read_transactions(csv_path, profile):
    records = []
    with Path(csv_path).open(encoding=profile.get("encoding", "utf-8"), newline="") as stream:
        reader = csv.DictReader(stream, delimiter=profile.get("delimiter", ","))
        if reader.fieldnames is None:
            raise ValueError("CSV has no header")
        reader.fieldnames = [header.lstrip("\ufeff").strip() for header in reader.fieldnames]
        required = ("date", "ticker", "side", "quantity", "price")
        for field in required:
            if profile["columns"].get(field) not in reader.fieldnames:
                raise ValueError(f"Missing CSV column for {field}")
        for row in reader:
            try:
                if None in row:
                    raise ValueError("Too many CSV fields")
                records.append(normalize_row(row, profile))
            except (ValueError, TypeError) as error:
                raise ValueError(f"CSV line {reader.line_num}: {error}") from error
    # Brokers may export newest first; preserve source order on the same date.
    return sorted(records, key=lambda record: record[0]["date"])


def aggregate(records):
    positions = {}
    transactions = []
    for transaction, name, market in records:
        transactions.append(transaction)
        ticker = transaction["ticker"]
        position = positions.setdefault(ticker, {
            "ticker": ticker,
            "name": name,
            "market": market,
            "currency": transaction["currency"],
            "quantity": 0.0,
            "avg_price": 0.0,
            "cost": 0.0,
        })
        if position["currency"] != transaction["currency"]:
            raise ValueError(f"Mixed currencies for {ticker}")
        if name:
            position["name"] = name
        if market:
            position["market"] = market
        quantity = transaction["quantity"]
        previous = position["quantity"]
        if transaction["side"] == "buy":
            total = previous + quantity
            position["avg_price"] = (
                previous * position["avg_price"] + quantity * transaction["price"]
            ) / total
            position["quantity"] = total
            position["cost"] += quantity * transaction["price"] + transaction["fee"]
        else:
            remaining = previous - quantity
            if remaining < 0 and not math.isclose(previous, quantity, rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(f"Sell exceeds holdings for {ticker} on {transaction['date']}")
            if math.isclose(remaining, 0, abs_tol=1e-12):
                position.update(quantity=0.0, avg_price=0.0, cost=0.0)
            else:
                position["quantity"] = remaining
                position["cost"] *= remaining / previous
    return [position for position in positions.values() if position["quantity"] > 0], transactions


def import_csv(csv_path, profile, out_path):
    positions, transactions = aggregate(read_transactions(csv_path, profile))
    holdings = {
        "updated": datetime.now(timezone.utc).isoformat(),
        "base_currency": "KRW",
        "positions": positions,
        "transactions": transactions,
    }
    destination = Path(out_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as stream:
        stream.write(OUTPUT_COMMENT)
        yaml.safe_dump(holdings, stream, allow_unicode=True, sort_keys=False)
    return holdings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "private" / "holdings.yaml")
    args = parser.parse_args()
    try:
        import_csv(args.csv_path, load_profile(args.profile), args.out)
    except (OSError, ValueError, KeyError, yaml.YAMLError) as error:
        parser.exit(1, f"Import failed: {error}\n")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
