
import unittest
from pathlib import Path
from unittest.mock import patch

from modules.products import add_product, get_all_products
from modules.sales import (
    create_sale,
    get_all_sales,
    get_sale_details,
    void_sale
)
from modules.inventory import get_stock_history


class TestSales(unittest.TestCase):

    def setUp(self):
        self.test_db = Path(__file__).parent / "test_sales.db"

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

        add_product(
            "MOU-001",
            "Logitech Mouse",
            "Accessories",
            10,
            20,
            5,
            2
        )

        products = get_all_products()

        self.laptop_id = next(
            p["id"] for p in products if p["sku"] == "LAP-001"
        )

        self.mouse_id = next(
            p["id"] for p in products if p["sku"] == "MOU-001"
        )

    def tearDown(self):
        if self.test_db.exists():
            self.test_db.unlink()

    def test_create_sale(self):
        result = create_sale(
            [
                {"product_id": self.laptop_id, "quantity": 2}
            ],
            "John Smith"
        )

        self.assertIsNotNone(result["sale_id"])
        self.assertEqual(result["total_amount"], 1400)

    def test_multiple_products_sale(self):
        result = create_sale(
            [
                {"product_id": self.laptop_id, "quantity": 2},
                {"product_id": self.mouse_id, "quantity": 3}
            ],
            "Emma Wilson"
        )

        self.assertEqual(result["total_amount"], 1460)
        self.assertEqual(result["total_cost"], 1030)
        self.assertEqual(result["gross_profit"], 430)

    def test_stock_decreases_after_sale(self):
        create_sale(
            [
                {"product_id": self.laptop_id, "quantity": 2}
            ]
        )

        products = get_all_products()

        laptop = next(
            p for p in products if p["id"] == self.laptop_id
        )

        self.assertEqual(laptop["stock_quantity"], 8)

    def test_prevent_overselling(self):
        with self.assertRaises(ValueError):
            create_sale(
                [
                    {"product_id": self.laptop_id, "quantity": 20}
                ]
            )

        self.assertEqual(get_all_sales(), [])

        products = get_all_products()

        laptop = next(
            p for p in products if p["id"] == self.laptop_id
        )

        self.assertEqual(laptop["stock_quantity"], 10)

    def test_duplicate_product_items_prevent_overselling(self):
        with self.assertRaises(ValueError):
            create_sale(
                [
                    {"product_id": self.laptop_id, "quantity": 6},
                    {"product_id": self.laptop_id, "quantity": 6}
                ]
            )

        self.assertEqual(get_all_sales(), [])

        products = get_all_products()

        laptop = next(
            p for p in products if p["id"] == self.laptop_id
        )

        self.assertEqual(laptop["stock_quantity"], 10)

    def test_void_sale_restores_stock(self):
        result = create_sale(
            [
                {"product_id": self.laptop_id, "quantity": 3}
            ]
        )

        void_sale(result["sale_id"])

        products = get_all_products()

        laptop = next(
            p for p in products if p["id"] == self.laptop_id
        )

        self.assertEqual(laptop["stock_quantity"], 10)

        sale = get_sale_details(result["sale_id"])

        self.assertEqual(sale["status"], "voided")

    def test_sale_stock_history(self):
        result = create_sale(
            [
                {"product_id": self.laptop_id, "quantity": 2}
            ]
        )

        history = get_stock_history(self.laptop_id)

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["quantity_change"], -2)
        self.assertEqual(history[0]["reference_id"], result["sale_id"])

    def test_invalid_quantity(self):
        with self.assertRaises(ValueError):
            create_sale(
                [
                    {"product_id": self.laptop_id, "quantity": 0}
                ]
            )

        self.assertEqual(get_all_sales(), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
