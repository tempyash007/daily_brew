"""Build the support SQLite database from the generated CSV files."""

import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
DB_PATH = ROOT / "support.db"


def build_database():
    connection = sqlite3.connect(DB_PATH)
    try:
        connection.executescript("""
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS tickets;
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY, customer_phone TEXT NOT NULL, customer_name TEXT NOT NULL,
            created_at TEXT NOT NULL, status TEXT NOT NULL, courier TEXT, awb TEXT,
            pincode TEXT NOT NULL, items TEXT NOT NULL, total REAL NOT NULL
        );
        CREATE TABLE tickets (
            ticket_id TEXT PRIMARY KEY, customer_phone TEXT NOT NULL, created_at TEXT NOT NULL,
            channel TEXT NOT NULL, message TEXT NOT NULL, status TEXT NOT NULL
        );
        CREATE INDEX idx_orders_phone_created ON orders(customer_phone, created_at DESC);
        CREATE INDEX idx_orders_awb ON orders(awb);
        CREATE INDEX idx_tickets_phone_status ON tickets(customer_phone, status);
        """)
        with (DATA_DIR / "orders.csv").open(newline="", encoding="utf-8") as file:
            orders = list(csv.DictReader(file))
        connection.executemany(
            """INSERT INTO orders
            (order_id, customer_phone, customer_name, created_at, status, courier, awb, pincode, items, total)
            VALUES (:order_id, :customer_phone, :customer_name, :created_at, :status, :courier, :awb, :pincode, :items, :total)""",
            orders,
        )
        with (DATA_DIR / "tickets.csv").open(newline="", encoding="utf-8") as file:
            tickets = list(csv.DictReader(file))
        connection.executemany(
            """INSERT INTO tickets
            (ticket_id, customer_phone, created_at, channel, message, status)
            VALUES (:ticket_id, :customer_phone, :created_at, :channel, :message, :status)""",
            tickets,
        )
        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    build_database()
    print(f"rebuilt {DB_PATH}")
