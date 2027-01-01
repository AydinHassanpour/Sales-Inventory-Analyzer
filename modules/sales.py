
from database.database import get_connection
from datetime import datetime


def create_sale(items, customer_name="", invoice_number=None):
    """Create an atomic sale with stock validation."""

    if not items:
        raise ValueError("Sale must contain at least one product.")

    if invoice_number is None:
        invoice_number = "INV-" + datetime.now().strftime(
            "%Y%m%d%H%M%S%f"
        )

    # Combine repeated products into one quantity.
    quantities = {}

    for item in items:
        product_id = item.get("product_id")
        quantity = item.get("quantity")

        if (
            not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            raise ValueError("Quantity must be a positive integer.")

        quantities[product_id] = (
            quantities.get(product_id, 0) + quantity
        )

    prepared_items = []
    total_amount = 0
    total_cost = 0

    with get_connection() as connection:

        for product_id, quantity in quantities.items():

            product = connection.execute("""
                SELECT *
                FROM products
                WHERE id = ? AND is_active = 1
            """, (product_id,)).fetchone()

            if product is None:
                raise ValueError(f"Product {product_id} not found.")

            if product["stock_quantity"] < quantity:
                raise ValueError(
                    f"Insufficient stock for {product['name']}."
                )

            unit_price = product["selling_price"]
            unit_cost = product["purchase_price"]

            line_total = unit_price * quantity
            line_cost = unit_cost * quantity
            line_profit = line_total - line_cost

            total_amount += line_total
            total_cost += line_cost

            prepared_items.append({
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": unit_price,
                "unit_cost": unit_cost,
                "line_total": line_total,
                "line_cost": line_cost,
                "line_profit": line_profit
            })

        gross_profit = total_amount - total_cost

        cursor = connection.execute("""
            INSERT INTO sales (
                invoice_number,
                sale_date,
                customer_name,
                total_amount,
                total_cost,
                gross_profit,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'completed')
        """, (
            invoice_number,
            datetime.now().isoformat(timespec="seconds"),
            customer_name.strip(),
            total_amount,
            total_cost,
            gross_profit
        ))

        sale_id = cursor.lastrowid

        for item in prepared_items:

            connection.execute("""
                INSERT INTO sale_items (
                    sale_id,
                    product_id,
                    quantity,
                    unit_price,
                    unit_cost,
                    line_total,
                    line_cost,
                    line_profit
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                sale_id,
                item["product_id"],
                item["quantity"],
                item["unit_price"],
                item["unit_cost"],
                item["line_total"],
                item["line_cost"],
                item["line_profit"]
            ))

            connection.execute("""
                UPDATE products
                SET
                    stock_quantity = stock_quantity - ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (
                item["quantity"],
                item["product_id"]
            ))

            connection.execute("""
                INSERT INTO stock_movements (
                    product_id,
                    movement_type,
                    quantity_change,
                    reference_type,
                    reference_id,
                    note
                )
                VALUES (?, 'sale', ?, 'sale', ?, ?)
            """, (
                item["product_id"],
                -item["quantity"],
                sale_id,
                f"Invoice {invoice_number}"
            ))

    return {
        "sale_id": sale_id,
        "invoice_number": invoice_number,
        "total_amount": total_amount,
        "total_cost": total_cost,
        "gross_profit": gross_profit
    }


def get_all_sales():
    """Return all sales."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT *
            FROM sales
            ORDER BY sale_date DESC
        """)

        return [dict(row) for row in cursor.fetchall()]


def get_sale_details(sale_id):
    """Return sale information and its items."""

    with get_connection() as connection:

        sale = connection.execute("""
            SELECT *
            FROM sales
            WHERE id = ?
        """, (sale_id,)).fetchone()

        if sale is None:
            return None

        items = connection.execute("""
            SELECT
                sale_items.*,
                products.name AS product_name,
                products.sku AS product_sku
            FROM sale_items
            JOIN products
                ON products.id = sale_items.product_id
            WHERE sale_items.sale_id = ?
        """, (sale_id,)).fetchall()

        result = dict(sale)
        result["items"] = [dict(item) for item in items]

        return result


def void_sale(sale_id):
    """Cancel a completed sale and restore stock."""

    with get_connection() as connection:

        sale = connection.execute("""
            SELECT *
            FROM sales
            WHERE id = ?
        """, (sale_id,)).fetchone()

        if sale is None:
            raise ValueError("Sale not found.")

        if sale["status"] != "completed":
            raise ValueError("Sale is already voided.")

        items = connection.execute("""
            SELECT *
            FROM sale_items
            WHERE sale_id = ?
        """, (sale_id,)).fetchall()

        for item in items:

            connection.execute("""
                UPDATE products
                SET
                    stock_quantity = stock_quantity + ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (
                item["quantity"],
                item["product_id"]
            ))

            connection.execute("""
                INSERT INTO stock_movements (
                    product_id,
                    movement_type,
                    quantity_change,
                    reference_type,
                    reference_id,
                    note
                )
                VALUES (?, 'sale_void', ?, 'sale', ?, ?)
            """, (
                item["product_id"],
                item["quantity"],
                sale_id,
                f"Cancelled invoice {sale['invoice_number']}"
            ))

        connection.execute("""
            UPDATE sales
            SET status = 'voided'
            WHERE id = ?
        """, (sale_id,))

        return True
