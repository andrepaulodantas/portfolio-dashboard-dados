"""Consultas analíticas sobre o DuckDB publicado pelo pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import duckdb

from aurora.config import warehouse_path


class DatabaseMissing(FileNotFoundError):
    """O arquivo DuckDB ainda não foi gerado."""


@dataclass(frozen=True)
class Filters:
    start: date
    end: date
    category: str | None = None
    store_id: int | None = None


def _connect(db: Path | None = None) -> duckdb.DuckDBPyConnection:
    path = db or warehouse_path()
    if not path.exists():
        raise DatabaseMissing(
            "Banco analítico ausente. Execute o pipeline (python -m aurora.pipeline)."
        )
    return duckdb.connect(str(path), read_only=True)


def _where(filters: Filters) -> tuple[str, list[object]]:
    clauses = ["sale_date BETWEEN ? AND ?"]
    params: list[object] = [filters.start, filters.end]
    if filters.category:
        clauses.append("category = ?")
        params.append(filters.category)
    if filters.store_id is not None:
        clauses.append("store_id = ?")
        params.append(filters.store_id)
    return " AND ".join(clauses), params


def _rows(sql: str, params: list[object], db: Path | None = None) -> list[dict[str, object]]:
    connection = _connect(db)
    try:
        cursor = connection.execute(sql, params)
        columns = [item[0] for item in cursor.description]
        records = []
        for row in cursor.fetchall():
            record = {}
            for column, value in zip(columns, row):
                record[column] = _plain(value)
            records.append(record)
        return records
    finally:
        connection.close()


def _plain(value: object) -> object:
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, float):
        return float(value)
    if isinstance(value, int) and not isinstance(value, bool):
        return int(value)
    return value


def meta(db: Path | None = None) -> dict[str, object]:
    bounds = _rows(
        "SELECT MIN(sale_date) AS min_date, MAX(sale_date) AS max_date FROM fact_sales",
        [],
        db,
    )[0]
    categories = [
        str(row["category"])
        for row in _rows(
            "SELECT category FROM dim_product GROUP BY category ORDER BY category",
            [],
            db,
        )
    ]
    stores = _rows(
        """
        SELECT store_id, store_name, short_name, city, state
        FROM dim_store
        ORDER BY store_name
        """,
        [],
        db,
    )
    counts = _rows(
        """
        SELECT
          (SELECT COUNT(*) FROM dim_product) AS products,
          (SELECT COUNT(*) FROM fact_sales) AS rows
        """,
        [],
        db,
    )[0]
    return {
        "min_date": bounds["min_date"],
        "max_date": bounds["max_date"],
        "categories": categories,
        "stores": stores,
        "products": counts["products"],
        "rows": counts["rows"],
    }


def kpis(filters: Filters, db: Path | None = None) -> dict[str, object]:
    where, params = _where(filters)
    sql = f"""
        SELECT
          COALESCE(CAST(ROUND(SUM(net_amount), 2) AS DOUBLE), 0) AS revenue,
          COALESCE(COUNT(DISTINCT sale_id), 0) AS tickets,
          COALESCE(
            CAST(ROUND(SUM(net_amount) / NULLIF(COUNT(DISTINCT sale_id), 0), 2) AS DOUBLE),
            0
          ) AS avg_ticket,
          COALESCE(CAST(ROUND(SUM(quantity), 2) AS DOUBLE), 0) AS units,
          COALESCE(CAST(ROUND(SUM(discount_amount), 2) AS DOUBLE), 0) AS discount
        FROM fact_sales
        WHERE {where}
    """
    return _rows(sql, params, db)[0]


def sales_by_period(filters: Filters, granularity: str, db: Path | None = None) -> list[dict[str, object]]:
    trunc = {
        "day": "sale_date",
        "week": "CAST(date_trunc('week', sale_date) AS DATE)",
        "month": "CAST(date_trunc('month', sale_date) AS DATE)",
    }.get(granularity)
    if trunc is None:
        raise ValueError("granularidade deve ser day, week ou month")
    where, params = _where(filters)
    sql = f"""
        SELECT
          {trunc} AS period,
          CAST(ROUND(SUM(net_amount), 2) AS DOUBLE) AS revenue,
          CAST(ROUND(SUM(quantity), 2) AS DOUBLE) AS units,
          COUNT(DISTINCT sale_id) AS tickets
        FROM fact_sales
        WHERE {where}
        GROUP BY 1
        ORDER BY 1
    """
    return _rows(sql, params, db)


def sales_by_category(filters: Filters, db: Path | None = None) -> list[dict[str, object]]:
    where, params = _where(filters)
    sql = f"""
        SELECT
          category,
          CAST(ROUND(SUM(net_amount), 2) AS DOUBLE) AS revenue,
          CAST(ROUND(SUM(quantity), 2) AS DOUBLE) AS units,
          COUNT(DISTINCT sale_id) AS tickets
        FROM fact_sales
        WHERE {where}
        GROUP BY category
        ORDER BY revenue DESC, category
    """
    return _rows(sql, params, db)


def sales_by_store(filters: Filters, db: Path | None = None) -> list[dict[str, object]]:
    where, params = _where(filters)
    sql = f"""
        SELECT
          store_id,
          store_name,
          short_name,
          city,
          state,
          CAST(ROUND(SUM(net_amount), 2) AS DOUBLE) AS revenue,
          CAST(ROUND(SUM(quantity), 2) AS DOUBLE) AS units,
          COUNT(DISTINCT sale_id) AS tickets
        FROM fact_sales
        WHERE {where}
        GROUP BY store_id, store_name, short_name, city, state
        ORDER BY revenue DESC, store_name
    """
    return _rows(sql, params, db)


def top_products(filters: Filters, limit: int = 10, db: Path | None = None) -> list[dict[str, object]]:
    where, params = _where(filters)
    params = [*params, limit]
    sql = f"""
        SELECT
          product_id,
          product_name,
          category,
          CAST(ROUND(SUM(net_amount), 2) AS DOUBLE) AS revenue,
          CAST(ROUND(SUM(quantity), 2) AS DOUBLE) AS units,
          COUNT(DISTINCT sale_id) AS tickets
        FROM fact_sales
        WHERE {where}
        GROUP BY product_id, product_name, category
        ORDER BY revenue DESC, product_name
        LIMIT ?
    """
    return _rows(sql, params, db)
