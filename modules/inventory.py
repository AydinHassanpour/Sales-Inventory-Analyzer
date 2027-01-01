
from database.database import get_connection


VALID_MOVEMENT_TYPES = {
    "purchase",
    "sale",
    "adjustment",
    "return",
    "sale_void"
}


def adjust_stock(
    product_id,
    quantity_change,
    movement_type="adjustment",
    note=""
):
    """
    Change product stock and record the movement.

    Positive quantity_change increases stock.
    Negative quantity_change decreases stock.
    """

    if movement_type not in VALID_MOVEMENT_TYPES:
        raise ValueError("Invalid stock movement type.")

    if not isinstance(quantity_change, int) or isinstance(quantity_change, bool):
        raise ValueError("Quantity change must be an integer.")

    if quantity_change == 0:
        raise ValueError("Quantity change cannot be zero.")

    with get_connection() as connection:

        product = connection.execute("""
            SELECT stock_quantity
            FROM products
            WHERE id = ? AND is_active = 1
        """, (product_id,)).fetchone()

        if product is None:
            raise ValueError("Product not found.")

        new_quantity = product["stock_quantity"] + quantity_change

        if new_quantity < 0:
            raise ValueError("Insufficient stock.")

        connection.execute("""
            UPDATE products
            SET
                stock_quantity = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_quantity, product_id))

        connection.execute("""
            INSERT INTO stock_movements (
                product_id,
                movement_type,
                quantity_change,
                note
            )
            VALUES (?, ?, ?, ?)
        """, (
            product_id,
            movement_type,
            quantity_change,
            note.strip()
        ))

    return new_quantity


def get_stock_history(product_id):
    """Return stock movement history for a product."""

    with get_connection() as connection:

        cursor = connection.execute("""
            SELECT *
            FROM stock_movements
            WHERE product_id = ?
            ORDER BY id DESC
        """, (product_id,))

        return [dict(row) for row in cursor.fetchall()]


def get_inventory_summary():
    """Return basic inventory statistics."""

    with get_connection() as connection:

        result = connection.execute("""
            SELECT
                COUNT(*) AS total_products,
                COALESCE(SUM(stock_quantity), 0) AS total_units,
                COALESCE(
                    SUM(stock_quantity * purchase_price), 0
                ) AS inventory_value,
                SUM(
                    CASE
                        WHEN stock_quantity <= min_stock_level
                        THEN 1 ELSE 0
                    END
                ) AS low_stock_count
            FROM products
            WHERE is_active = 1
        """).fetchone()

        return dict(result)
