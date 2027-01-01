
from database.database import get_connection


def get_sales_summary(start_date=None, end_date=None):
    """
    Return financial summary for completed sales.

    Dates must use YYYY-MM-DD format.
    """

    query = """
        SELECT
            COUNT(*) AS total_orders,
            COALESCE(SUM(total_amount), 0) AS total_revenue,
            COALESCE(SUM(total_cost), 0) AS total_cost,
            COALESCE(SUM(gross_profit), 0) AS gross_profit,
            COALESCE(AVG(total_amount), 0) AS average_order_value
        FROM sales
        WHERE status = 'completed'
    """

    params = []

    if start_date:
        query += " AND date(sale_date) >= date(?)"
        params.append(start_date)

    if end_date:
        query += " AND date(sale_date) <= date(?)"
        params.append(end_date)

    with get_connection() as connection:
        row = connection.execute(query, params).fetchone()

        return {
            "total_orders": row["total_orders"],
            "total_revenue": row["total_revenue"],
            "total_cost": row["total_cost"],
            "gross_profit": row["gross_profit"],
            "average_order_value": round(
                row["average_order_value"], 2
            )
        }


def get_top_selling_products(limit=10):
    """Return products ranked by quantity sold."""

    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                products.id AS product_id,
                products.sku,
                products.name,
                SUM(sale_items.quantity) AS total_quantity_sold,
                SUM(sale_items.line_total) AS total_revenue,
                SUM(sale_items.line_profit) AS total_profit
            FROM sale_items
            JOIN sales ON sales.id = sale_items.sale_id
            JOIN products ON products.id = sale_items.product_id
            WHERE sales.status = 'completed'
            GROUP BY products.id, products.sku, products.name
            ORDER BY total_quantity_sold DESC, total_revenue DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]


def get_daily_sales(days=30):
    """Return daily sales statistics for the last N days."""

    if not isinstance(days, int) or isinstance(days, bool) or days <= 0:
        raise ValueError("Days must be a positive integer.")

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                date(sale_date) AS sale_day,
                COUNT(*) AS total_orders,
                SUM(total_amount) AS total_revenue,
                SUM(gross_profit) AS gross_profit
            FROM sales
            WHERE
                status = 'completed'
                AND date(sale_date) >= date('now', ?)
            GROUP BY date(sale_date)
            ORDER BY sale_day ASC
        """, (f"-{days - 1} days",)).fetchall()

        return [dict(row) for row in rows]


def get_monthly_sales(year=None):
    """Return monthly sales statistics for a given year."""

    with get_connection() as connection:
        query = """
            SELECT
                strftime('%m', sale_date) AS month,
                COUNT(*) AS total_orders,
                SUM(total_amount) AS total_revenue,
                SUM(total_cost) AS total_cost,
                SUM(gross_profit) AS gross_profit
            FROM sales
            WHERE
                status = 'completed'
                AND strftime('%Y', sale_date) = ?
            GROUP BY strftime('%m', sale_date)
            ORDER BY month ASC
        """

        if year is None:
            row = connection.execute(
                "SELECT strftime('%Y', 'now') AS current_year"
            ).fetchone()
            year = row["current_year"]

        rows = connection.execute(query, (str(year),)).fetchall()

        return [dict(row) for row in rows]


def get_yearly_sales():
    """Return yearly sales statistics."""

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                strftime('%Y', sale_date) AS year,
                COUNT(*) AS total_orders,
                SUM(total_amount) AS total_revenue,
                SUM(total_cost) AS total_cost,
                SUM(gross_profit) AS gross_profit
            FROM sales
            WHERE status = 'completed'
            GROUP BY strftime('%Y', sale_date)
            ORDER BY year ASC
        """).fetchall()

        return [dict(row) for row in rows]


def get_sales_by_date_range(start_date, end_date):
    """
    Return daily sales report between two dates.

    Both dates must use YYYY-MM-DD format.
    """

    from datetime import date

    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except (ValueError, TypeError):
        raise ValueError("Dates must use YYYY-MM-DD format.")

    if start > end:
        raise ValueError("Start date cannot be after end date.")

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                date(sale_date) AS sale_day,
                COUNT(*) AS total_orders,
                SUM(total_amount) AS total_revenue,
                SUM(total_cost) AS total_cost,
                SUM(gross_profit) AS gross_profit
            FROM sales
            WHERE
                status = 'completed'
                AND date(sale_date) BETWEEN date(?) AND date(?)
            GROUP BY date(sale_date)
            ORDER BY sale_day ASC
        """, (start_date, end_date)).fetchall()

        return [dict(row) for row in rows]


def get_best_revenue_products(limit=10):
    """Return products ranked by total sales revenue."""

    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                products.id AS product_id,
                products.sku,
                products.name,
                SUM(sale_items.quantity) AS total_quantity_sold,
                SUM(sale_items.line_total) AS total_revenue,
                SUM(sale_items.line_profit) AS total_profit
            FROM sale_items
            JOIN sales ON sales.id = sale_items.sale_id
            JOIN products ON products.id = sale_items.product_id
            WHERE sales.status = 'completed'
            GROUP BY products.id, products.sku, products.name
            ORDER BY total_revenue DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]
