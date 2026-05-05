from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from src.adapters import marketplace, shopify, wholesale

ADAPTERS = {
    "shopify.json": shopify.normalize,
    "marketplace.json": marketplace.normalize,
    "wholesale.json": wholesale.normalize,
}


def reset_db(db_path: Path) -> sqlite3.Connection:
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute("create table items(store text, order_id text, sku text, qty integer, price real, stock integer)")
    return conn


def sync_feeds(data_dir: Path, db_path: Path) -> dict[str, object]:
    conn = reset_db(db_path)
    synced = 0
    errors: list[dict[str, str]] = []

    for filename, adapter in ADAPTERS.items():
        rows = json.loads((data_dir / filename).read_text(encoding="utf-8"))
        for row in rows:
            try:
                item = adapter(row)
                conn.execute(
                    "insert into items values (?,?,?,?,?,?)",
                    (item["store"], item["order_id"], item["sku"], item["qty"], item["price"], item["stock"]),
                )
                synced += 1
            except KeyError as error:
                errors.append({"file": filename, "error": f"missing field: {error}"})

    conn.commit()
    return {"synced_rows": synced, "errors": errors, "synced_at": datetime.utcnow().isoformat() + "Z"}


def build_report(db_path: Path) -> dict[str, object]:
    conn = sqlite3.connect(db_path)
    mismatched_prices = conn.execute(
        "select sku, min(price), max(price) from items group by sku having max(price) - min(price) > 5"
    ).fetchall()
    low_stock = conn.execute("select store, sku, stock from items where stock < 10").fetchall()
    order_count = conn.execute("select count(distinct order_id) from items").fetchone()[0]
    return {
        "orders_synced": order_count,
        "mismatched_prices": [{"sku": sku, "low": low, "high": high} for sku, low, high in mismatched_prices],
        "low_stock": [{"store": store, "sku": sku, "stock": stock} for store, sku, stock in low_stock],
    }


def write_report(out_dir: Path, report: dict[str, object], sync_log: dict[str, object]) -> str:
    out_dir.mkdir(exist_ok=True)
    (out_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (out_dir / "sync-log.json").write_text(json.dumps(sync_log, indent=2), encoding="utf-8")
    lines = [f"orders synced: {report['orders_synced']}", f"feed rows synced: {sync_log['synced_rows']}", "price mismatches:"]
    lines.extend(f"- {row['sku']}: ${row['low']} to ${row['high']}" for row in report["mismatched_prices"])
    lines.append("low stock:")
    lines.extend(f"- {row['store']} {row['sku']}: {row['stock']} units" for row in report["low_stock"])
    output = "\n".join(lines)
    (out_dir / "example-output.txt").write_text(output, encoding="utf-8")
    return output
