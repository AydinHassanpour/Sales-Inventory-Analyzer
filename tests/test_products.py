
import unittest
import sqlite3
from pathlib import Path
from unittest.mock import patch

from modules.products import (
    add_product,
    get_all_products,
    get_product_by_id,
    search_products,
    update_product,
    update_product_with_stock,
    delete_product,
    get_low_stock_products
)

from modules.inventory import get_stock_history


class TestProducts(unittest.TestCase):

    def setUp(self):
        self.test_db = Path(__file__).parent / "test_products.db"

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

    def tearDown(self):
        if self.test_db.exists():
            self.test_db.unlink()

    # ==========================================
    # EXISTING TESTS
    # ==========================================

    def test_add_product(self):
        result = add_product(
            "LAP-001",
            "Dell Laptop",
            "Electronics",
            50000,
            65000,
            10,
            3
        )

        self.assertTrue(result)

        products = get_all_products()
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["sku"], "LAP-001")

    def test_duplicate_sku(self):
        add_product("LAP-001", "Dell Laptop")

        with self.assertRaises(sqlite3.IntegrityError):
            add_product("LAP-001", "HP Laptop")

    def test_search_product(self):
        add_product("LAP-001", "Dell Laptop", "Electronics")

        results = search_products("Dell")

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "Dell Laptop")

    def test_update_product(self):
        add_product("LAP-001", "Dell Laptop")

        product = get_all_products()[0]

        result = update_product(
            product["id"],
            "LAP-001",
            "Dell XPS",
            "Electronics",
            55000,
            75000,
            5
        )

        self.assertTrue(result)

        updated = get_product_by_id(product["id"])

        self.assertEqual(updated["name"], "Dell XPS")
        self.assertEqual(updated["selling_price"], 75000)

    def test_soft_delete_product(self):
        add_product("LAP-001", "Dell Laptop")

        product = get_all_products()[0]

        result = delete_product(product["id"])

        self.assertTrue(result)
        self.assertEqual(get_all_products(), [])
        self.assertIsNone(get_product_by_id(product["id"]))

    def test_low_stock_products(self):
        add_product(
            "LAP-001",
            "Dell Laptop",
            "Electronics",
            50000,
            65000,
            2,
            5
        )

        low_stock = get_low_stock_products()

        self.assertEqual(len(low_stock), 1)
        self.assertEqual(low_stock[0]["stock_quantity"], 2)

    # ==========================================
    # NEW ATOMIC UPDATE TESTS
    # ==========================================

    def test_update_product_with_stock(self):
        add_product(
            "LAP-001",
            "Dell Laptop",
            "Electronics",
            50000,
            65000,
            10,
            3
        )

        product = get_all_products()[0]

        result = update_product_with_stock(
            product_id=product["id"],
            sku="LAP-001",
            name="Dell XPS",
            category="Computers",
            purchase_price=55000,
            selling_price=75000,
            stock_quantity=10,
            min_stock_level=5
        )

        updated = get_product_by_id(product["id"])

        self.assertEqual(updated["name"], "Dell XPS")
        self.assertEqual(updated["category"], "Computers")
        self.assertEqual(updated["purchase_price"], 55000)
        self.assertEqual(updated["selling_price"], 75000)
        self.assertEqual(updated["stock_quantity"], 10)

        self.assertEqual(result["old_stock"], 10)
        self.assertEqual(result["new_stock"], 10)
        self.assertEqual(result["stock_change"], 0)

    def test_update_product_with_stock_increase(self):
        add_product(
            "LAP-001",
            "Dell Laptop",
            stock_quantity=10
        )

        product = get_all_products()[0]

        result = update_product_with_stock(
            product["id"],
            "LAP-001",
            "Dell Laptop",
            "Electronics",
            50000,
            65000,
            15,
            3
        )

        updated = get_product_by_id(product["id"])
        history = get_stock_history(product["id"])

        self.assertEqual(updated["stock_quantity"], 15)
        self.assertEqual(result["stock_change"], 5)

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["quantity_change"], 5)
        self.assertEqual(history[0]["movement_type"], "purchase")

    def test_update_product_with_stock_decrease(self):
        add_product(
            "LAP-001",
            "Dell Laptop",
            stock_quantity=10
        )

        product = get_all_products()[0]

        result = update_product_with_stock(
            product["id"],
            "LAP-001",
            "Dell Laptop",
            "Electronics",
            50000,
            65000,
            6,
            3
        )

        updated = get_product_by_id(product["id"])
        history = get_stock_history(product["id"])

        self.assertEqual(updated["stock_quantity"], 6)
        self.assertEqual(result["stock_change"], -4)

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["quantity_change"], -4)
        self.assertEqual(history[0]["movement_type"], "adjustment")

    def test_update_product_without_stock_change(self):
        add_product(
            "LAP-001",
            "Dell Laptop",
            stock_quantity=10
        )

        product = get_all_products()[0]

        update_product_with_stock(
            product["id"],
            "LAP-001",
            "Dell XPS",
            "Electronics",
            55000,
            75000,
            10,
            3
        )

        history = get_stock_history(product["id"])

        self.assertEqual(len(history), 0)

    def test_update_product_duplicate_sku(self):
        add_product(
            "LAP-001",
            "Dell Laptop",
            stock_quantity=10
        )

        add_product(
            "LAP-002",
            "HP Laptop",
            stock_quantity=5
        )

        products = get_all_products()
        first_product = products[0]

        with self.assertRaises(sqlite3.IntegrityError):
            update_product_with_stock(
                first_product["id"],
                "LAP-002",
                "Dell XPS",
                "Electronics",
                55000,
                75000,
                15,
                3
            )

        unchanged = get_product_by_id(first_product["id"])

        self.assertEqual(unchanged["name"], "Dell Laptop")
        self.assertEqual(unchanged["stock_quantity"], 10)

        self.assertEqual(
            get_stock_history(first_product["id"]),
            []
        )

    def test_atomic_rollback_on_stock_history_failure(self):
        add_product(
            "LAP-001",
            "Dell Laptop",
            stock_quantity=10
        )

        product = get_all_products()[0]
        product_id = product["id"]

        # Create a trigger that forces stock history insertion to fail.
        from database.database import get_connection

        with get_connection() as connection:
            connection.execute("""
                CREATE TRIGGER fail_stock_history_insert
                BEFORE INSERT ON stock_movements
                BEGIN
                    SELECT RAISE(ABORT, 'Forced stock history failure');
                END;
            """)

        # Product update and stock update must both roll back.
        with self.assertRaises(sqlite3.IntegrityError):
            update_product_with_stock(
                product_id,
                "LAP-001",
                "Dell XPS",
                "Computers",
                55000,
                75000,
                15,
                3
            )

        # Verify that the original product information remains unchanged.
        unchanged = get_product_by_id(product_id)

        self.assertEqual(unchanged["name"], "Dell Laptop")
        self.assertEqual(unchanged["category"], "")
        self.assertEqual(unchanged["purchase_price"], 0)
        self.assertEqual(unchanged["selling_price"], 0)
        self.assertEqual(unchanged["stock_quantity"], 10)

        self.assertEqual(get_stock_history(product_id), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
