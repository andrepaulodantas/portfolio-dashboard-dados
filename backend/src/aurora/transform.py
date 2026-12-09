"""Transformações do fato de vendas.

O valor de cada linha é fechado em centavos: bruto = quantidade × preço,
desconto = bruto × taxa, líquido = bruto − desconto. Cupom é o `sale_id`.
"""

from __future__ import annotations

from datetime import date

import pandas as pd

from aurora.generate import Extract
from aurora.schema import FACT_COLUMNS


def monetary_columns(
    quantity: pd.Series,
    unit_price: pd.Series,
    discount_rate: pd.Series,
) -> tuple[pd.Series, pd.Series, pd.Series]:
    gross_cents = (quantity * unit_price * 100).round()
    discount_cents = (gross_cents * discount_rate).round()
    net_cents = gross_cents - discount_cents
    return gross_cents / 100, discount_cents / 100, net_cents / 100


def with_amounts(sales: pd.DataFrame) -> pd.DataFrame:
    out = sales.copy()
    gross, discount, net = monetary_columns(
        out["quantity"], out["unit_price"], out["discount_rate"]
    )
    out["gross_amount"] = gross
    out["discount_amount"] = discount
    out["net_amount"] = net
    return out


def build_fact(extract: Extract) -> pd.DataFrame:
    sales = with_amounts(extract.sales)
    fact = sales.merge(
        extract.products[["product_id", "sku", "product_name", "category"]],
        on="product_id",
        how="left",
        validate="many_to_one",
    )
    fact = fact.merge(
        extract.stores[
            ["store_id", "store_name", "short_name", "city", "state", "region"]
        ],
        on="store_id",
        how="left",
        validate="many_to_one",
    )
    if fact["product_name"].isna().any() or fact["store_name"].isna().any():
        raise ValueError("venda com loja ou produto desconhecido")
    fact["sale_date"] = pd.to_datetime(fact["sale_date"])
    return fact[FACT_COLUMNS]


def filter_fact(
    fact: pd.DataFrame,
    start: date,
    end: date,
    category: str | None = None,
    store_id: int | None = None,
) -> pd.DataFrame:
    dates = pd.to_datetime(fact["sale_date"]).dt.normalize()
    mask = (dates >= pd.Timestamp(start)) & (dates <= pd.Timestamp(end))
    if category:
        mask = mask & (fact["category"] == category)
    if store_id is not None:
        mask = mask & (fact["store_id"] == store_id)
    return fact.loc[mask].copy()


def kpis(fact: pd.DataFrame) -> dict[str, float | int]:
    if fact.empty:
        return {
            "revenue": 0.0,
            "tickets": 0,
            "avg_ticket": 0.0,
            "units": 0.0,
            "discount": 0.0,
        }
    revenue_raw = float(fact["net_amount"].sum())
    tickets = int(fact["sale_id"].nunique())
    return {
        "revenue": round(revenue_raw, 2),
        "tickets": tickets,
        "avg_ticket": round(revenue_raw / tickets, 2) if tickets else 0.0,
        "units": round(float(fact["quantity"].sum()), 2),
        "discount": round(float(fact["discount_amount"].sum()), 2),
    }


def _grouped(fact: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    grouped = fact.groupby(keys, as_index=False).agg(
        revenue=("net_amount", "sum"),
        units=("quantity", "sum"),
        tickets=("sale_id", "nunique"),
    )
    grouped["revenue"] = grouped["revenue"].round(2)
    grouped["units"] = grouped["units"].round(2)
    grouped["tickets"] = grouped["tickets"].astype(int)
    return grouped


def sales_by_period(fact: pd.DataFrame, granularity: str) -> pd.DataFrame:
    columns = ["period", "revenue", "units", "tickets"]
    if fact.empty:
        return pd.DataFrame(columns=columns)
    frame = fact.copy()
    dates = pd.to_datetime(frame["sale_date"])
    if granularity == "day":
        frame["period"] = dates.dt.date
    elif granularity == "week":
        frame["period"] = (dates - pd.to_timedelta(dates.dt.day_of_week, unit="D")).dt.date
    elif granularity == "month":
        frame["period"] = dates.dt.to_period("M").dt.to_timestamp().dt.date
    else:
        raise ValueError("granularidade deve ser day, week ou month")
    grouped = _grouped(frame, ["period"])
    return grouped.sort_values("period").reset_index(drop=True)


def sales_by_category(fact: pd.DataFrame) -> pd.DataFrame:
    columns = ["category", "revenue", "units", "tickets"]
    if fact.empty:
        return pd.DataFrame(columns=columns)
    grouped = _grouped(fact, ["category"])
    return grouped.sort_values(["revenue", "category"], ascending=[False, True]).reset_index(
        drop=True
    )


def sales_by_store(fact: pd.DataFrame) -> pd.DataFrame:
    columns = ["store_id", "store_name", "short_name", "city", "state", "revenue", "units", "tickets"]
    if fact.empty:
        return pd.DataFrame(columns=columns)
    grouped = _grouped(fact, ["store_id", "store_name", "short_name", "city", "state"])
    return grouped.sort_values(["revenue", "store_name"], ascending=[False, True]).reset_index(
        drop=True
    )


def top_products(fact: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    columns = ["product_id", "product_name", "category", "revenue", "units", "tickets"]
    if fact.empty:
        return pd.DataFrame(columns=columns)
    grouped = _grouped(fact, ["product_id", "product_name", "category"])
    ranked = grouped.sort_values(
        ["revenue", "product_name"], ascending=[False, True]
    ).reset_index(drop=True)
    return ranked.head(limit)
