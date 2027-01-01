
import unittest
from pathlib import Path
from unittest.mock import patch

from modules.products import add_product, get_all_products
from modules.inventory import (
    adjust_stock,
    get_stock_history,
    get_inventory_summary
)


class TestInventory(unittest.TestCase):

    def setUp(self):
        self.test_db = Path(__file__).parent / "test_inventory.db"

        if self.test_db.exists():
            self.test_db.unlink()

        patcher = patch(
            "database.database.DATABASE_PATH",
            self.test_db
        )

        patcher.start()
        self.addCleanup(patcher.stop)

        import database.database as database_module
        database_module.initialize_database()

        add_product(
            "LAP-001",
            "Dell Laptop",
            "Electronics",
            500,
            700,
            10,
            3
        )

        self.product_id = get_all_products()[0]["id"]

    def tearDown(self):
        if self.test_db.exists():
            self.test_db.unlink()

    def test_increase_stock(self):
        result = adjust_stock(
            self.product_id,
            20,
            "purchase",
            "New stock purchase"
        )

        self.assertEqual(result, 30)

    def test_decrease_stock(self):
        result = adjust_stock(
            self.product_id,
            -3,
            "sale",
            "Product sold"
        )

        self.assertEqual(result, 7)

    def test_prevent_negative_stock(self):
        with self.assertRaises(ValueError):
            adjust_stock(
                self.product_id,
                -20,
                "sale"
            )

    def test_stock_history(self):
        adjust_stock(
            self.product_id,
            5,
            "purchase"
        )

        history = get_stock_history(self.product_id)

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["quantity_change"], 5)

    def test_inventory_summary(self):
        summary = get_inventory_summary()

        self.assertEqual(summary["total_products"], 1)
        self.assertEqual(summary["total_units"], 10)
        self.assertEqual(summary["inventory_value"], 5000)

    def test_invalid_movement_type(self):
        with self.assertRaises(ValueError):
            adjust_stock(
                self.product_id,
                5,
                "invalid_type"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
