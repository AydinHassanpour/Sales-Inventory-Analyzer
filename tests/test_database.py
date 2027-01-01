
import unittest
import sqlite3
from pathlib import Path
from contextlib import closing

import database.database as database_module


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.test_db = Path(__file__).parent / "test_database.db"

        if self.test_db.exists():
            self.test_db.unlink()

        self.original_path = database_module.DATABASE_PATH
        database_module.DATABASE_PATH = self.test_db

        database_module.initialize_database()

    def tearDown(self):
        database_module.DATABASE_PATH = self.original_path

        if self.test_db.exists():
            self.test_db.unlink()

    def test_all_tables_created(self):
        with closing(sqlite3.connect(self.test_db)) as connection:
            cursor = connection.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
            """)

            tables = {row[0] for row in cursor.fetchall()}

        expected_tables = {
            "products",
            "sales",
            "sale_items",
            "stock_movements"
        }

        self.assertTrue(expected_tables.issubset(tables))

    def test_products_table_columns(self):
        with closing(sqlite3.connect(self.test_db)) as connection:
            cursor = connection.execute(
                "PRAGMA table_info(products)"
            )

            columns = {row[1] for row in cursor.fetchall()}

        self.assertIn("sku", columns)
        self.assertIn("name", columns)
        self.assertIn("purchase_price", columns)
        self.assertIn("stock_quantity", columns)

    def test_foreign_keys_enabled(self):
        with closing(sqlite3.connect(self.test_db)) as connection:
            cursor = connection.execute(
                "PRAGMA foreign_key_list(sale_items)"
            )

            foreign_keys = cursor.fetchall()

        self.assertEqual(len(foreign_keys), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
