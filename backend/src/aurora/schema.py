"""Colunas publicadas pelo pipeline."""

RAW_COLUMNS = [
    "line_id",
    "sale_id",
    "sale_date",
    "store_id",
    "product_id",
    "quantity",
    "unit_price",
    "discount_rate",
]

PRODUCT_COLUMNS = [
    "product_id",
    "sku",
    "product_name",
    "category",
    "unit_price",
    "sold_by",
]

STORE_COLUMNS = [
    "store_id",
    "store_name",
    "short_name",
    "city",
    "state",
    "region",
]

FACT_COLUMNS = [
    "line_id",
    "sale_id",
    "sale_date",
    "store_id",
    "store_name",
    "short_name",
    "city",
    "state",
    "region",
    "product_id",
    "sku",
    "product_name",
    "category",
    "quantity",
    "unit_price",
    "discount_rate",
    "gross_amount",
    "discount_amount",
    "net_amount",
]
