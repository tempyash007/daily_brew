"""Create reproducible sample orders and support tickets."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


SEED = 20261212
TOTAL_ORDERS = 1000
TOTAL_TICKETS = 40
DATA_DIR = Path(__file__).parent / "data"
ORDER_FIELDS = [
    "order_id", "customer_phone", "customer_name", "created_at", "status",
    "courier", "awb", "pincode", "items", "total",
]
TICKET_FIELDS = ["ticket_id", "customer_phone", "created_at", "channel", "message", "status"]

CUSTOMERS = [
    ("9876500011", "Asha R", "560034"), ("9876500022", "Rohit K", "400050"),
    ("9876500033", "Meera S", "110017"), ("9876500044", "Arjun P", "600028"),
    ("9876500055", "Nisha M", "700091"), ("9876500066", "Kabir J", "411001"),
    ("9876500077", "Ishita D", "500081"), ("9876500088", "Vikram S", "560001"),
    ("9876500099", "Priya N", "302017"), ("9876500100", "Aditya G", "380015"),
    ("9876500111", "Sneha T", "682016"), ("9876500122", "Manav B", "226010"),
    ("9876500133", "Rhea C", "122002"), ("9876500144", "Dev A", "751001"),
    ("9876500155", "Ananya V", "201301"), ("9876500166", "Karan L", "160019"),
]
PRODUCTS = [
    ("Cold Brew 6-pack x1", 540), ("Beans 250g x2", 798),
    ("Instant Coffee x3", 747), ("Hazelnut Cold Brew x1", 599),
    ("Cold Brew 6-pack x1; Beans 250g x1", 939),
]
COURIERS = ["Delhivery", "BlueDart", "Ecom Express", "XpressBees"]


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def make_awb(courier, number):
    prefix = {"Delhivery": "DL", "BlueDart": "BD", "Ecom Express": "EC", "XpressBees": "XB"}[courier]
    return f"{prefix}{number:06d}"


def make_orders(randomizer):
    path = DATA_DIR / "orders.csv"
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    for offset in range(TOTAL_ORDERS - len(rows)):
        order_number = 10235 + offset
        phone, name, pincode = randomizer.choice(CUSTOMERS)
        product, total = randomizer.choice(PRODUCTS)
        status = randomizer.choices(["packed", "shipped", "delivered", "returned"], weights=[18, 27, 45, 10], k=1)[0]
        if offset < 80:
            status = "shipped"
            created = datetime(2026, 11, 1, 8, 0) + timedelta(minutes=offset * 37)
        else:
            created = datetime(2026, 10, 28, 9, 0) + timedelta(minutes=randomizer.randint(0, 29 * 24 * 60))
        courier = "" if status == "packed" else randomizer.choice(COURIERS)
        awb = "" if status == "packed" else make_awb(courier, 910000 + offset)
        rows.append({
            "order_id": f"DB{order_number}", "customer_phone": phone, "customer_name": name,
            "created_at": created.strftime("%Y-%m-%dT%H:%M:%S"), "status": status,
            "courier": courier, "awb": awb, "pincode": pincode, "items": product, "total": total,
        })
    write_csv(path, ORDER_FIELDS, rows[:TOTAL_ORDERS])


def make_tickets(randomizer):
    path = DATA_DIR / "tickets.csv"
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    messages = [
        "Can you tell me where my order is?", "My package has not arrived yet",
        "Please check my tracking details", "The parcel arrived damaged",
        "I want to return this order", "Wrong item received",
        "Can I change my delivery address?", "Please cancel my order",
    ]
    channels = ["whatsapp", "email", "phone"]
    for offset in range(TOTAL_TICKETS - len(rows)):
        phone, _, _ = randomizer.choice(CUSTOMERS)
        if offset in (0, 1, 2):
            phone = "9876500011"
        if offset in (3, 4):
            phone = "9876500033"
        created = datetime(2026, 11, 26, 9, 0) + timedelta(minutes=offset * 23)
        rows.append({
            "ticket_id": f"T{503 + offset}", "customer_phone": phone,
            "created_at": created.strftime("%Y-%m-%dT%H:%M:%S"), "channel": randomizer.choice(channels),
            "message": randomizer.choice(messages), "status": randomizer.choices(["open", "closed"], weights=[65, 35], k=1)[0],
        })
    rows[2]["status"] = rows[3]["status"] = rows[4]["status"] = "open"
    write_csv(path, TICKET_FIELDS, rows[:TOTAL_TICKETS])


if __name__ == "__main__":
    rng = random.Random(SEED)
    make_orders(rng)
    make_tickets(rng)
    print(f"wrote {TOTAL_ORDERS} orders and {TOTAL_TICKETS} tickets to {DATA_DIR}")
