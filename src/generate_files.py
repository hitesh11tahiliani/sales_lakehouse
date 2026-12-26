"""Create small fake sales files in the landing volume.

customers and products are the same on every run; each run adds one new orders file.
A few bad rows are included on purpose so the silver step has something to clean.
"""
import argparse
import csv
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

NUM_CUSTOMERS = 20
NUM_PRODUCTS = 10
NUM_ORDERS = 100


def make_customers():
    rng = random.Random(1)  # fixed seed: same customers every run
    cities = ["Mumbai", "Delhi", "Pune", "Bengaluru", "Chennai"]
    rows = [
        {
            "customer_id": i,
            "name": f"Customer {i}",
            "email": f"customer{i}@example.com",
            "city": rng.choice(cities),
        }
        for i in range(1, NUM_CUSTOMERS + 1)
    ]
    rows[4]["email"] = ""         # bad row: missing email
    rows.append(dict(rows[0]))    # bad row: duplicate customer
    return rows


def make_products():
    rng = random.Random(2)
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


def make_orders(run_time, run_id):
    rows = [
        {
            "order_id": f"{run_id}-{i:04d}",
            "customer_id": random.randint(1, NUM_CUSTOMERS),
            "product_id": random.randint(1, NUM_PRODUCTS),
            "quantity": random.randint(1, 5),
            "order_ts": (run_time - timedelta(minutes=random.randint(0, 1440))).isoformat(),
        }
        for i in range(1, NUM_ORDERS + 1)
    ]
    rows[10]["customer_id"] = None   # bad row: missing customer
    rows[20]["quantity"] = -1        # bad row: negative quantity
    rows.append(dict(rows[0]))       # bad row: duplicate order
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
    landing = Path(parser.parse_args().landing_path)

    run_time = datetime.now(timezone.utc).replace(microsecond=0)
    run_id = run_time.strftime("%Y%m%d%H%M%S")

    write_csv(landing / "customers" / "customers.csv", make_customers())
    write_csv(landing / "products" / "products.csv", make_products())
    write_json_lines(landing / "orders" / f"orders_{run_id}.json", make_orders(run_time, run_id))


if __name__ == "__main__":
    main()
