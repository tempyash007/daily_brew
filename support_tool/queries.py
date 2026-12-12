"""Plain SQLite queries used by the Daily Brew support tool."""

import json
import re
import sqlite3
from datetime import date
from pathlib import Path


DB_PATH = Path(__file__).parent / "support.db"
PHONE_PATTERN = re.compile(r"^\d{10}$")
ORDER_ID_PATTERN = re.compile(r"^DB\d+$", re.IGNORECASE)


def _connect(db_path=DB_PATH):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def _rows(query, parameters=(), db_path=DB_PATH):
    connection = _connect(db_path)
    try:
        return [dict(row) for row in connection.execute(query, parameters).fetchall()]
    finally:
        connection.close()


def _normalize(term):
    return str(term).strip().upper()


def search(term, db_path=DB_PATH):
    """Find all orders for the customer identified by phone, order ID, or AWB."""
    normalized = _normalize(term)
    if not normalized:
        return []
    if PHONE_PATTERN.fullmatch(normalized):
        query = """
            SELECT * FROM orders
            WHERE customer_phone = ?
            ORDER BY created_at DESC
        """
        return _rows(query, (normalized,), db_path)

    if ORDER_ID_PATTERN.fullmatch(normalized):
        lookup_query = "SELECT customer_phone FROM orders WHERE order_id = ?"
    else:
        lookup_query = "SELECT customer_phone FROM orders WHERE UPPER(awb) = ?"
    connection = _connect(db_path)
    try:
        match = connection.execute(lookup_query, (normalized,)).fetchone()
    finally:
        connection.close()
    if match is None:
        return []

    return _rows(
        """SELECT * FROM orders
        WHERE customer_phone = ?
        ORDER BY created_at DESC""",
        (match["customer_phone"],),
        db_path,
    )


def latest_order(phone, db_path=DB_PATH):
    """Return the newest order for a phone number, or None."""
    normalized = _normalize(phone)
    rows = _rows(
        """SELECT * FROM orders
        WHERE customer_phone = ?
        ORDER BY created_at DESC
        LIMIT 1""",
        (normalized,),
        db_path,
    )
    return rows[0] if rows else None


def open_tickets(db_path=DB_PATH):
    """Return open tickets joined to each customer's newest order."""
    query = """
        SELECT
            t.ticket_id,
            t.customer_phone,
            t.created_at AS ticket_created_at,
            t.channel,
            t.message,
            t.status AS ticket_status,
            o.order_id AS latest_order_id,
            o.customer_name AS latest_order_customer_name,
            o.created_at AS latest_order_created_at,
            o.status AS latest_order_status,
            o.courier AS latest_order_courier,
            o.awb AS latest_order_awb,
            o.pincode AS latest_order_pincode,
            o.items AS latest_order_items,
            o.total AS latest_order_total
        FROM tickets AS t
        LEFT JOIN orders AS o
          ON o.customer_phone = t.customer_phone
         AND o.created_at = (
             SELECT MAX(o2.created_at)
             FROM orders AS o2
             WHERE o2.customer_phone = t.customer_phone
         )
        WHERE t.status = ?
        ORDER BY t.created_at DESC
    """
    return _rows(query, ("open",), db_path)


def old_shipped_orders(reference_date=None, db_path=DB_PATH):
    """Flag shipped orders older than seven days before the supplied date."""
    reference = reference_date or date.today().isoformat()
    query = """
        SELECT * FROM orders
        WHERE status = ?
          AND status != ?
          AND created_at < datetime(?, '-7 days')
        ORDER BY created_at ASC
    """
    return _rows(query, ("shipped", "delivered", reference), db_path)


def customers_with_multiple_open_tickets(db_path=DB_PATH):
    """Flag customers who have more than one open ticket."""
    query = """
        SELECT customer_phone, COUNT(*) AS open_ticket_count
        FROM tickets
        WHERE status = ?
        GROUP BY customer_phone
        HAVING COUNT(*) > ?
        ORDER BY open_ticket_count DESC, customer_phone
    """
    return _rows(query, ("open", 1), db_path)


if __name__ == "__main__":
    reference = "2026-11-26"
    print("search by phone:")
    print(json.dumps(search(" 9876500011 "), indent=2))
    print("search by order ID:")
    print(json.dumps(search("db10232"), indent=2))
    print("search by AWB:")
    print(json.dumps(search(" dl883201 "), indent=2))
    print("latest order:")
    print(json.dumps(latest_order("9876500011"), indent=2))
    print("open tickets with latest order:")
    print(json.dumps(open_tickets(), indent=2))
    print(f"old shipped orders before {reference} minus 7 days:")
    old_orders = old_shipped_orders(reference)
    print(json.dumps({"count": len(old_orders), "first_two": old_orders[:2]}, indent=2))
    print("customers with more than one open ticket:")
    print(json.dumps(customers_with_multiple_open_tickets(), indent=2))
