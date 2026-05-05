from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
DB = ROOT / "hub.db"


def normalize_shopify(row):
    return {"store": "shopify", "order_id": row["id"], "sku": row["line"]["sku"], "qty": row["line"]["qty"], "price": row["line"]["price"], "stock": row["inventory"]}


def normalize_marketplace(row):
    return {"store": "marketplace", "order_id": row["orderNumber"], "sku": row["itemSku"], "qty": row["quantity"], "price": row["salePrice"], "stock": row["available"]}


def normalize_wholesale(row):
    return {"store": "wholesale", "order_id": row["order"], "sku": row["sku"], "qty": row["units"], "price": row["unit_price"], "stock": row["stock_on_hand"]}


ADAPTERS = {
    "shopify.json": normalize_shopify,
    "marketplace.json": normalize_marketplace,
    "wholesale.json": normalize_wholesale,
}


def reset_db():
    if DB.exists():
        DB.unlink()
    conn = sqlite3.connect(DB)
    conn.execute("create table items(store text, order_id text, sku text, qty integer, price real, stock integer)")
    for filename, adapter in ADAPTERS.items():
        rows = json.loads((DATA / filename).read_text(encoding="utf-8"))
        for row in rows:
            item = adapter(row)
            conn.execute("insert into items values (?,?,?,?,?,?)", (item["store"], item["order_id"], item["sku"], item["qty"], item["price"], item["stock"]))
    conn.commit()
    return conn


def build_report():
    conn = reset_db()
    mismatched_prices = conn.execute(
        "select sku, min(price), max(price) from items group by sku having max(price) - min(price) > 5"
    ).fetchall()
    low_stock = conn.execute("select store, sku, stock from items where stock < 10").fetchall()
    order_count = conn.execute("select count(distinct order_id) from items").fetchone()[0]
    report = {
        "orders_synced": order_count,
        "mismatched_prices": [{"sku": sku, "low": low, "high": high} for sku, low, high in mismatched_prices],
        "low_stock": [{"store": store, "sku": sku, "stock": stock} for store, sku, stock in low_stock],
    }
    return report


def main():
    OUT.mkdir(exist_ok=True)
    report = build_report()
    (OUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = [f"orders synced: {report['orders_synced']}", "price mismatches:"]
    lines.extend(f"- {row['sku']}: ${row['low']} to ${row['high']}" for row in report["mismatched_prices"])
    lines.append("low stock:")
    lines.extend(f"- {row['store']} {row['sku']}: {row['stock']} units" for row in report["low_stock"])
    (OUT / "example-output.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
