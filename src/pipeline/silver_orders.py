"""Silver orders: remove duplicates, keep good rows, and set bad rows aside in quarantine."""
from pyspark import pipelines as dp

SILVER = spark.conf.get("silver_schema")  # set in resources/pipeline.yml

# Every rule must be true for a row to reach silver_orders.
# Results show in the pipeline's quality tab.
RULES = {
    "has_order_id": "order_id IS NOT NULL",
    "has_customer": "customer_id IS NOT NULL",
    "positive_quantity": "quantity IS NOT NULL AND quantity > 0",
}
IS_GOOD = " AND ".join(f"({rule})" for rule in RULES.values())


def unique_orders():
    return spark.readStream.table("bronze_orders").dropDuplicates(["order_id"])


@dp.table(name=f"{SILVER}.silver_orders", comment="Clean orders, one row per order_id")
@dp.expect_all_or_drop(RULES)
def silver_orders():
    return unique_orders().selectExpr(
        "order_id",
        "customer_id",
        "product_id",
        "quantity",
        "CAST(order_ts AS TIMESTAMP) AS order_ts",
    )


@dp.table(name=f"{SILVER}.quarantine_orders", comment="Orders that failed a quality rule")
def quarantine_orders():
    return unique_orders().where(f"NOT ({IS_GOOD})")
