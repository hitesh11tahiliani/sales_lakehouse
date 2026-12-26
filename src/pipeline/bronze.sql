-- Bronze: load raw files from the landing volume as they are. Cleaning happens in silver.
-- Streaming tables remember which files were loaded, so each run reads only new files.
-- ${landing_path} is set in resources/pipeline.yml.

CREATE OR REFRESH STREAMING TABLE customers
COMMENT 'Raw customers from CSV files'
AS SELECT
  *,
  _metadata.file_path AS source_file,
  current_timestamp() AS ingested_at
FROM STREAM read_files('${landing_path}/customers', format => 'csv', header => true);

CREATE OR REFRESH STREAMING TABLE products
COMMENT 'Raw products from CSV files'
AS SELECT
  *,
  _metadata.file_path AS source_file,
  current_timestamp() AS ingested_at
FROM STREAM read_files('${landing_path}/products', format => 'csv', header => true);

CREATE OR REFRESH STREAMING TABLE orders
COMMENT 'Raw orders from JSON files'
AS SELECT
  *,
  _metadata.file_path AS source_file,
  current_timestamp() AS ingested_at
FROM STREAM read_files('${landing_path}/orders', format => 'json');
