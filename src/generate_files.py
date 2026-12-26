"""Create small fake sales files in the landing volume, one batch at a time.

Batch 1: 5 new customers, 10 products and 15 good orders.
Batch 2: 8 orders (5 good, 1 duplicate, 2 bad) and 3 customer changes (update, delete, insert).
The data is fixed, so running a batch again rewrites the same files and adds no new rows.
"""
import argparse
import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

NUM_PRODUCTS = 10

BATCH_1_TIME = "2026-01-01T09:00:00"
BATCH_2_TIME = "2026-01-02T09:00:00"


def customer(customer_id, name, city, operation, updated_at):
    return {
        "customer_id": customer_id,
        "name": name,
        "email": f"customer{customer_id}@example.com",
        "city": city,
        "operation": operation,
        "updated_at": updated_at,
    }


def make_customers(batch):
    if batch == 1:
        cities = ["Mumbai", "Pune", "Delhi", "Chennai", "Hyderabad"]
        return [
            customer(i, f"Customer {i}", city, "INSERT", BATCH_1_TIME)
            for i, city in enumerate(cities, start=1)
        ]
    return [
        customer(2, "Customer 2", "Bengaluru", "UPDATE", BATCH_2_TIME),  # moved from Pune
        customer(4, "Customer 4", "Chennai", "DELETE", BATCH_2_TIME),
        customer(6, "Customer 6", "Kolkata", "INSERT", BATCH_2_TIME),
    ]


def make_products():
    rng = random.Random(2)  # fixed seed: same products every run
    categories = ["Electronics", "Clothing", "Home"]
    return [
        {
            "product_id": i,
            "product_name": f"Product {i}",
            "category": rng.choice(categories),
            "price": round(rng.uniform(100, 5000), 2),
        }
        for i in range(1, NUM_PRODUCTS + 1)
    ]


def make_order(order_id, start_time):
    rng = random.Random(order_id)  # same order_id always gives the same order
    return {
        "order_id": order_id,
        "customer_id": rng.choice([1, 2, 3, 5]),
        "product_id": rng.randint(1, NUM_PRODUCTS),
        "quantity": rng.randint(1, 5),
        "order_ts": (datetime.fromisoformat(start_time) + timedelta(minutes=order_id)).isoformat(),
    }


def make_orders(batch):
    if batch == 1:
        return [make_order(i, BATCH_1_TIME) for i in range(1, 16)]

    rows = [make_order(i, BATCH_2_TIME) for i in range(16, 21)]
    rows.append(make_order(1, BATCH_1_TIME))                             # duplicate of order 1
    rows.append({**make_order(21, BATCH_2_TIME), "customer_id": None})   # bad: missing customer
    rows.append({**make_order(22, BATCH_2_TIME), "quantity": -1})        # bad: negative quantity
    return rows


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {path}")


def write_json_lines(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(row) + "\n" for row in rows)
    print(f"Wrote {len(rows)} rows to {path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--landing-path", required=True, help="Folder to write files into")
    parser.add_argument("--batch", type=int, choices=[1, 2], default=1, help="Which batch to create")
    args = parser.parse_args()
    landing = Path(args.landing_path)

    write_csv(landing / "customers" / f"customers_batch{args.batch}.csv", make_customers(args.batch))
    write_json_lines(landing / "orders" / f"orders_batch{args.batch}.json", make_orders(args.batch))
    if args.batch == 1:
        write_csv(landing / "products" / "products_batch1.csv", make_products())


if __name__ == "__main__":
    main()
