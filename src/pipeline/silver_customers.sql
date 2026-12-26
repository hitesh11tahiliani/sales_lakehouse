-- Silver customers: keep the full history of each customer (SCD type 2).
-- An update closes the old row (__END_AT is filled) and adds a new current row (__END_AT is NULL).
-- A delete only closes the row, so the history stays.

CREATE OR REFRESH STREAMING TABLE ${silver_schema}.silver_customers
COMMENT 'Customer history, one row per version';

CREATE FLOW customers_cdc AS
AUTO CDC INTO ${silver_schema}.silver_customers
FROM STREAM bronze_customers
KEYS (customer_id)
APPLY AS DELETE WHEN operation = 'DELETE'
SEQUENCE BY updated_at
COLUMNS customer_id, name, email, city
STORED AS SCD TYPE 2;
