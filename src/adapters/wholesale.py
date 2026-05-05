from __future__ import annotations


def normalize(row: dict) -> dict:
    return {
        "store": "wholesale",
        "order_id": row["order"],
        "sku": row["sku"],
        "qty": int(row["units"]),
        "price": float(row["unit_price"]),
        "stock": int(row["stock_on_hand"]),
    }
