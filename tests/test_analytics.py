
import unittest
from pathlib import Path
from unittest.mock import patch

from modules.products import add_product, get_all_products
from modules.sales import create_sale, void_sale

from modules.analytics import (
    get_sales_summary,
    get_top_selling_products,
    get_daily_sales,
    get_monthly_sales,
    get_yearly_sales,
    get_sales_by_date_range,
    get_best_revenue_products
)


class TestAnalytics(unittest.TestCase):

    def setUp(self):
        self.test_db = Path(__file__).parent / "test_analytics.db"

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
            20,
            3
        )

        add_product(
            "MOU-001",
            "Logitech Mouse",
            "Accessories",
            10,
            20,
            30,
            5
        )

        products = get_all_products()

        product_ids = {
            product["sku"]: product["id"]
            for product in products
        }

        self.laptop_id = product_ids["LAP-001"]
        self.mouse_id = product_ids["MOU-001"]

        # First sale:
        # 2 laptops + 3 mice = 1460 revenue
        # 1030 cost = 430 profit

        self.sale_1 = create_sale(
            [
                {"product_id": self.laptop_id, "quantity": 2},
                {"product_id": self.mouse_id, "quantity": 3}
            ],
            "John Smith"
        )

        # Second sale:
        # 1 laptop + 5 mice = 800 revenue
        # 550 cost = 250 profit

        self.sale_2 = create_sale(
            [
                {"product_id": self.laptop_id, "quantity": 1},
                {"product_id": self.mouse_id, "quantity": 5}
            ],
            "Emma Wilson"
        )

    def tearDown(self):
        if self.test_db.exists():
            self.test_db.unlink()

    def test_sales_summary(self):
        summary = get_sales_summary()

        self.assertEqual(summary["total_orders"], 2)
        self.assertEqual(summary["total_revenue"], 2260)
        self.assertEqual(summary["total_cost"], 1580)
        self.assertEqual(summary["gross_profit"], 680)
        self.assertEqual(summary["average_order_value"], 1130)

    def test_top_selling_products(self):
        products = get_top_selling_products()

        self.assertEqual(len(products), 2)
        self.assertEqual(products[0]["sku"], "MOU-001")
        self.assertEqual(products[0]["total_quantity_sold"], 8)

    def test_best_revenue_products(self):
        products = get_best_revenue_products()

        self.assertEqual(products[0]["sku"], "LAP-001")
        self.assertEqual(products[0]["total_revenue"], 2100)

    def test_daily_sales(self):
        daily = get_daily_sales(days=30)

        self.assertEqual(len(daily), 1)
        self.assertEqual(daily[0]["total_orders"], 2)
        self.assertEqual(daily[0]["total_revenue"], 2260)

    def test_monthly_sales(self):
        monthly = get_monthly_sales()

        self.assertEqual(len(monthly), 1)
        self.assertEqual(monthly[0]["total_orders"], 2)
        self.assertEqual(monthly[0]["total_revenue"], 2260)

    def test_yearly_sales(self):
        yearly = get_yearly_sales()

        self.assertEqual(len(yearly), 1)
        self.assertEqual(yearly[0]["total_orders"], 2)
        self.assertEqual(yearly[0]["gross_profit"], 680)

    def test_date_range_report(self):
        report = get_sales_by_date_range(
            "2020-01-01",
            "2099-12-31"
        )

        self.assertEqual(len(report), 1)
        self.assertEqual(report[0]["total_orders"], 2)
        self.assertEqual(report[0]["total_revenue"], 2260)

    def test_voided_sales_excluded(self):
        void_sale(self.sale_1["sale_id"])

        summary = get_sales_summary()

        self.assertEqual(summary["total_orders"], 1)
        self.assertEqual(summary["total_revenue"], 800)
        self.assertEqual(summary["gross_profit"], 250)

    def test_invalid_date_range(self):
        with self.assertRaises(ValueError):
            get_sales_by_date_range(
                "2026-12-31",
                "2026-01-01"
            )

    def test_invalid_date_format(self):
        with self.assertRaises(ValueError):
            get_sales_by_date_range(
                "invalid-date",
                "2026-12-31"
            )

    def test_invalid_product_limit(self):
        with self.assertRaises(ValueError):
            get_top_selling_products(limit=0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
