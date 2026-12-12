import csv
import sqlite3

from queries import (
    customers_with_multiple_open_tickets,
    old_shipped_orders,
    search,
)


def make_test_db(tmp_path):
    path = tmp_path / "test_support.db"
    connection = sqlite3.connect(path)
    connection.executescript("""
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY, customer_phone TEXT, customer_name TEXT,
            created_at TEXT, status TEXT, courier TEXT, awb TEXT,
            pincode TEXT, items TEXT, total REAL
        );
        CREATE TABLE tickets (
            ticket_id TEXT PRIMARY KEY, customer_phone TEXT, created_at TEXT,
            channel TEXT, message TEXT, status TEXT
        );
    """)
    connection.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("DB001", "9000000001", "Asha R", "2026-11-18T10:00:00", "shipped", "Delhivery", "DL001", "560034", "Cold Brew", 540),
            ("DB002", "9000000001", "Asha R", "2026-11-25T10:00:00", "delivered", "BlueDart", "BD002", "560034", "Beans", 798),
            ("DB003", "9000000001", "Asha R", "2026-11-19T10:00:00", "shipped", "Delhivery", "DL003", "560034", "Instant", 747),
            ("DB004", "9000000002", "Rohit K", "2026-11-10T10:00:00", "delivered", "BlueDart", "BD004", "400050", "Beans", 798),
            ("DB005", "9000000003", "Meera S", "2026-11-18T10:00:00", "shipped", "Delhivery", "DL005", "110017", "Cold Brew", 540),
        ],
    )
    connection.executemany(
        "INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?)",
        [
            ("T001", "9000000001", "2026-11-26T09:00:00", "whatsapp", "where is my order", "open"),
            ("T002", "9000000001", "2026-11-26T10:00:00", "email", "still waiting", "open"),
            ("T003", "9000000002", "2026-11-26T11:00:00", "email", "thanks", "closed"),
            ("T004", "9000000003", "2026-11-26T12:00:00", "whatsapp", "tracking", "open"),
        ],
    )
    connection.commit()
    connection.close()
    return path


def test_search_by_phone_order_id_and_awb(tmp_path):
    db_path = make_test_db(tmp_path)
    assert search(" 9000000001 ", db_path)[0]["order_id"] == "DB002"
    assert [row["order_id"] for row in search("db001", db_path)] == ["DB002", "DB003", "DB001"]
    assert [row["order_id"] for row in search(" dl001 ", db_path)] == ["DB002", "DB003", "DB001"]


def test_search_results_are_newest_first(tmp_path):
    results = search("9000000001", make_test_db(tmp_path))
    dates = [row["created_at"] for row in results]
    assert dates == sorted(dates, reverse=True)


def test_customer_with_no_orders_returns_empty(tmp_path):
    assert search("9000000099", make_test_db(tmp_path)) == []


def test_seven_day_flag_has_exact_boundary(tmp_path):
    flagged = old_shipped_orders("2026-11-26", make_test_db(tmp_path))
    assert [row["order_id"] for row in flagged] == ["DB001", "DB005"]
    assert "DB003" not in [row["order_id"] for row in flagged]


def test_delivered_orders_are_not_flagged(tmp_path):
    flagged = old_shipped_orders("2026-11-26", make_test_db(tmp_path))
    assert "DB004" not in [row["order_id"] for row in flagged]
    assert "DB002" not in [row["order_id"] for row in flagged]


def test_multiple_open_ticket_flag(tmp_path):
    flagged = customers_with_multiple_open_tickets(make_test_db(tmp_path))
    assert flagged == [{"customer_phone": "9000000001", "open_ticket_count": 2}]
