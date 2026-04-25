from typing import Any

from langchain_core.tools import tool

from db.connection import get_connection


@tool
def get_order_by_order_number(order_number: str) -> dict[str, Any] | None:
    """Fetch a single order and its line items by order number. Returns None if not found."""
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT o.*, c.full_name, c.email, c.loyalty_tier
            FROM orders o
            JOIN customers c USING (customer_id)
            WHERE o.order_number = %s
            """,
            (order_number,),
        )
        order = cursor.fetchone()
        if not order:
            return None
        cursor.execute(
            """
            SELECT oi.quantity, oi.unit_price, oi.line_total,
                   p.name AS product_name, p.sku
            FROM order_items oi
            JOIN products p USING (product_id)
            WHERE oi.order_id = %s
            """,
            (order["order_id"],),
        )
        order["items"] = cursor.fetchall()
        return order
    finally:
        cursor.close()
        conn.close()


@tool
def get_customer_history(customer_email: str) -> dict[str, Any]:
    """Return the customer record plus their last 5 support interactions."""
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM customers WHERE email = %s", (customer_email,)
        )
        customer = cursor.fetchone()
        if not customer:
            return {"customer": None, "interactions": []}
        cursor.execute(
            """
            SELECT si.*, o.order_number
            FROM support_interactions si
            LEFT JOIN orders o USING (order_id)
            WHERE si.customer_id = %s
            ORDER BY si.created_at DESC
            LIMIT 5
            """,
            (customer["customer_id"],),
        )
        return {"customer": customer, "interactions": cursor.fetchall()}
    finally:
        cursor.close()
        conn.close()


@tool
def get_orders_by_customer_email(customer_email: str) -> list[dict[str, Any]]:
    """Return all orders for a customer email, most recent first."""
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT o.order_number, o.status, o.total_amount,
                   o.created_at, o.tracking_number, o.carrier,
                   o.estimated_delivery
            FROM orders o
            JOIN customers c USING (customer_id)
            WHERE c.email = %s
            ORDER BY o.created_at DESC
            """,
            (customer_email,),
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
