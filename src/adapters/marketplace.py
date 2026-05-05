from __future__ import annotations


def normalize(row: dict) -> dict:
    return {
        "store": "marketplace",
        "order_id": row["orderNumber"],
        "sku": row["itemSku"],
        "qty": int(row["quantity"]),
        "price": float(row["salePrice"]),
        "stock": int(row["available"]),
    }
