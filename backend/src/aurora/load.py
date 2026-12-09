"""Publica Parquet e o banco DuckDB que a API lê."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd


def publish(
    sales: pd.DataFrame,
    products: pd.DataFrame,
    stores: pd.DataFrame,
    fact: pd.DataFrame,
    directory: Path,
) -> Path:
    raw_dir = directory / "raw"
    curated = directory / "curated"
    warehouse = directory / "warehouse"
    for path in (raw_dir, curated, warehouse):
        path.mkdir(parents=True, exist_ok=True)

    sales = sales.copy()
    fact = fact.copy()
    if not sales.empty:
        sales["sale_date"] = pd.to_datetime(sales["sale_date"]).dt.date
    if not fact.empty:
        fact["sale_date"] = pd.to_datetime(fact["sale_date"]).dt.date

    sales.to_parquet(raw_dir / "sales.parquet", index=False)
    products.to_parquet(raw_dir / "products.parquet", index=False)
    stores.to_parquet(raw_dir / "stores.parquet", index=False)
    fact.to_parquet(curated / "fact_sales.parquet", index=False)
    products.to_parquet(curated / "dim_product.parquet", index=False)
    stores.to_parquet(curated / "dim_store.parquet", index=False)

    db_path = warehouse / "aurora.duckdb"
    if db_path.exists():
        db_path.unlink()

    connection = duckdb.connect(str(db_path))
    try:
        connection.register("products_df", products)
        connection.register("stores_df", stores)
        connection.register("fact_df", fact)
        connection.execute("CREATE TABLE dim_product AS SELECT * FROM products_df")
        connection.execute("CREATE TABLE dim_store AS SELECT * FROM stores_df")
        connection.execute(
            """
            CREATE TABLE fact_sales AS
            SELECT
              CAST(line_id AS BIGINT) AS line_id,
              CAST(sale_id AS BIGINT) AS sale_id,
              CAST(sale_date AS DATE) AS sale_date,
              CAST(store_id AS INTEGER) AS store_id,
              store_name,
              short_name,
              city,
              state,
              region,
              CAST(product_id AS INTEGER) AS product_id,
              sku,
              product_name,
              category,
              CAST(quantity AS DOUBLE) AS quantity,
              CAST(unit_price AS DOUBLE) AS unit_price,
              CAST(discount_rate AS DOUBLE) AS discount_rate,
              CAST(gross_amount AS DOUBLE) AS gross_amount,
              CAST(discount_amount AS DOUBLE) AS discount_amount,
              CAST(net_amount AS DOUBLE) AS net_amount
            FROM fact_df
            """
        )
    finally:
        connection.close()
    return db_path
