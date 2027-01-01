
from database.database import get_connection


def add_product(
    sku,
    name,
    category="",
    purchase_price=0,
    selling_price=0,
    stock_quantity=0,
    min_stock_level=5
):
    """Add a new product to the database."""

    sku = str(sku).strip()
    name = str(name).strip()

    if not sku:
        raise ValueError("SKU cannot be empty.")

    if not name:
        raise ValueError("Product name cannot be empty.")

    if purchase_price < 0 or selling_price < 0:
        raise ValueError("Prices cannot be negative.")

    if stock_quantity < 0 or min_stock_level < 0:
        raise ValueError("Stock values cannot be negative.")

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO products (
                sku,
                name,
                category,
                purchase_price,
                selling_price,
                stock_quantity,
                min_stock_level
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            sku,
            name,
            category.strip(),
            purchase_price,
            selling_price,
            stock_quantity,
            min_stock_level
        ))

    return True


def get_all_products():
    """Return all active products."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT *
            FROM products
            WHERE is_active = 1
            ORDER BY name ASC
        """)

        return [dict(row) for row in cursor.fetchall()]


def get_product_by_id(product_id):
    """Find a product by its ID."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT *
            FROM products
            WHERE id = ? AND is_active = 1
        """, (product_id,))

        result = cursor.fetchone()

        return dict(result) if result else None


def search_products(keyword):
    """Search products by name, SKU or category."""

    keyword = f"%{keyword.strip()}%"

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT *
            FROM products
            WHERE is_active = 1
            AND (
                name LIKE ?
                OR sku LIKE ?
                OR category LIKE ?
            )
            ORDER BY name ASC
        """, (keyword, keyword, keyword))

        return [dict(row) for row in cursor.fetchall()]


def update_product(
    product_id,
    sku,
    name,
    category,
    purchase_price,
    selling_price,
    min_stock_level
):
    """Update product information, excluding current stock."""

    sku = str(sku).strip()
    name = str(name).strip()
    category = str(category).strip()

    if not sku or not name:
        raise ValueError("SKU and name are required.")

    if purchase_price < 0 or selling_price < 0:
        raise ValueError("Prices cannot be negative.")

    if min_stock_level < 0:
        raise ValueError("Minimum stock cannot be negative.")

    with get_connection() as connection:
        cursor = connection.execute("""
            UPDATE products
            SET
                sku = ?,
                name = ?,
                category = ?,
                purchase_price = ?,
                selling_price = ?,
                min_stock_level = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND is_active = 1
        """, (
            sku,
            name,
            category,
            purchase_price,
            selling_price,
            min_stock_level,
            product_id
        ))

        return cursor.rowcount > 0


def delete_product(product_id):
    """Soft-delete a product without deleting its sales history."""

    with get_connection() as connection:
        cursor = connection.execute("""
            UPDATE products
            SET
                is_active = 0,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND is_active = 1
        """, (product_id,))

        return cursor.rowcount > 0


def get_low_stock_products():
    """Return products at or below their minimum stock level."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT *
            FROM products
            WHERE is_active = 1
            AND stock_quantity <= min_stock_level
            ORDER BY stock_quantity ASC
        """)

        return [dict(row) for row in cursor.fetchall()]
def update_product_with_stock(
    product_id,
    sku,
    name,
    category,
    purchase_price,
    selling_price,
    stock_quantity,
    min_stock_level
):
    """
    Atomically update product information and stock.
    All changes are committed together or rolled back together.
    """

    sku = str(sku).strip()
    name = str(name).strip()
    category = str(category).strip()

    if not sku or not name:
        raise ValueError("SKU and name are required.")

    if purchase_price < 0 or selling_price < 0:
        raise ValueError("Prices cannot be negative.")

    if stock_quantity < 0 or min_stock_level < 0:
        raise ValueError("Stock values cannot be negative.")

    if not isinstance(stock_quantity, int) or isinstance(stock_quantity, bool):
        raise ValueError("Stock quantity must be an integer.")

    with get_connection() as connection:

        # Get current product
        product = connection.execute("""
            SELECT stock_quantity
            FROM products
            WHERE id = ? AND is_active = 1
        """, (product_id,)).fetchone()

        if product is None:
            raise ValueError("Product not found.")

        old_stock = product["stock_quantity"]
        stock_change = stock_quantity - old_stock

        # Update product information and stock
        cursor = connection.execute("""
            UPDATE products
            SET
                sku = ?,
                name = ?,
                category = ?,
                purchase_price = ?,
                selling_price = ?,
                stock_quantity = ?,
                min_stock_level = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND is_active = 1
        """, (
            sku,
            name,
            category,
            purchase_price,
            selling_price,
            stock_quantity,
            min_stock_level,
            product_id
        ))

        if cursor.rowcount == 0:
            raise ValueError("Product update failed.")

        # Record stock movement if quantity changed
        if stock_change != 0:

            movement_type = (
                "purchase" if stock_change > 0 else "adjustment"
            )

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
                stock_change,
                "Stock changed from product edit form."
            ))

    return {
        "old_stock": old_stock,
        "new_stock": stock_quantity,
        "stock_change": stock_change
    }