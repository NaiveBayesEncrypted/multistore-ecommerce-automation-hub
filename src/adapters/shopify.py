from __future__ import annotations


def normalize(row: dict) -> dict:
    return {
        "store": "shopify",
        "order_id": row["id"],
        "sku": row["line"]["sku"],
        "qty": int(row["line"]["qty"]),
        "price": float(row["line"]["price"]),
        "stock": int(row["inventory"]),
    }
