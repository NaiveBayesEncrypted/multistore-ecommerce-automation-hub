import unittest

from src.adapters.marketplace import normalize as normalize_marketplace
from src.adapters.shopify import normalize as normalize_shopify
from src.adapters.wholesale import normalize as normalize_wholesale


class AdapterTest(unittest.TestCase):
    def test_shopify_adapter_maps_nested_line_item(self):
        row = {"id": "S-1", "line": {"sku": "SKU-1", "qty": 2, "price": 19.99}, "inventory": 8}
        self.assertEqual(normalize_shopify(row)["order_id"], "S-1")
        self.assertEqual(normalize_shopify(row)["stock"], 8)

    def test_marketplace_adapter_maps_flat_fields(self):
        row = {"orderNumber": "M-1", "itemSku": "SKU-2", "quantity": 1, "salePrice": 29.99, "available": 4}
        self.assertEqual(normalize_marketplace(row)["sku"], "SKU-2")
        self.assertEqual(normalize_marketplace(row)["store"], "marketplace")

    def test_wholesale_adapter_maps_wholesale_fields(self):
        row = {"order": "W-1", "sku": "SKU-3", "units": 5, "unit_price": 9.99, "stock_on_hand": 12}
        self.assertEqual(normalize_wholesale(row)["qty"], 5)
        self.assertEqual(normalize_wholesale(row)["price"], 9.99)


if __name__ == "__main__":
    unittest.main()
