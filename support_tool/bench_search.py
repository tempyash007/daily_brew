"""Compare SQLite lookup speed with and without secondary indexes."""

import random
import shutil
import sqlite3
import tempfile
import time
from pathlib import Path


ROW_COUNT = 100_000
LOOKUP_COUNT = 300
SEED = 20261212


def build_database(path):
    connection = sqlite3.connect(path)
    connection.execute("""CREATE TABLE orders (
        order_id TEXT PRIMARY KEY,
        customer_phone TEXT NOT NULL,
        created_at TEXT NOT NULL,
        awb TEXT NOT NULL,
        status TEXT NOT NULL
    )""")
    rows = [
        (f"DB{number:06d}", f"98{number % 100000000:08d}",
         f"2026-11-{number % 28 + 1:02d}T12:00:00", f"DL{number:08d}", "shipped")
        for number in range(ROW_COUNT)
    ]
    connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", rows)
    connection.commit()
    return connection, rows


def time_lookups(connection, query, values):
    started = time.perf_counter()
    for value in values:
        connection.execute(query, (value,)).fetchall()
    connection.commit()
    return (time.perf_counter() - started) * 1000 / len(values)


def explain_phone(connection, phone):
    return [row[3] for row in connection.execute(
        "EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_phone = ? ORDER BY created_at DESC",
        (phone,),
    )]


def main():
    randomizer = random.Random(SEED)
    temp_dir = Path(tempfile.mkdtemp(prefix="daily_brew_bench_"))
    try:
        connection, rows = build_database(temp_dir / "bench.db")
        sample = randomizer.sample(rows, LOOKUP_COUNT)
        lookups = {
            "phone": ("SELECT * FROM orders WHERE customer_phone = ? ORDER BY created_at DESC", [row[1] for row in sample]),
            "order_id": ("SELECT * FROM orders WHERE order_id = ?", [row[0] for row in sample]),
            "awb": ("SELECT * FROM orders WHERE awb = ?", [row[3] for row in sample]),
        }
        without_indexes = {
            name: time_lookups(connection, query, values)
            for name, (query, values) in lookups.items()
        }
        plan_without = explain_phone(connection, rows[0][1])

        connection.execute("CREATE INDEX idx_bench_phone_created ON orders(customer_phone, created_at DESC)")
        connection.execute("CREATE INDEX idx_bench_awb ON orders(awb)")
        connection.commit()
        with_indexes = {
            name: time_lookups(connection, query, values)
            for name, (query, values) in lookups.items()
        }
        plan_with = explain_phone(connection, rows[0][1])
        connection.close()

        print(f"Rows: {ROW_COUNT:,}; random lookups per type: {LOOKUP_COUNT}")
        print("\n| Lookup | Without secondary index (ms) | With secondary index (ms) |")
        print("|---|---:|---:|")
        for name in lookups:
            print(f"| {name} | {without_indexes[name]:.4f} | {with_indexes[name]:.4f} |")
        print("\nEXPLAIN QUERY PLAN — phone lookup without secondary index:")
        for line in plan_without:
            print(" ", line)
        print("EXPLAIN QUERY PLAN — phone lookup with secondary index:")
        for line in plan_with:
            print(" ", line)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
