from datetime import date

import pandas as pd
import pytest

from aurora.transform import (
    filter_fact,
    kpis,
    sales_by_category,
    sales_by_period,
    sales_by_store,
    top_products,
    with_amounts,
)


def test_net_amount_for_a_ten_percent_discount() -> None:
    frame = pd.DataFrame(
        {"quantity": [2, 1], "unit_price": [10.0, 3.5], "discount_rate": [0.1, 0.0]}
    )
    out = with_amounts(frame)
    assert out.loc[0, "gross_amount"] == pytest.approx(20.0)
    assert out.loc[0, "discount_amount"] == pytest.approx(2.0)
    assert out.loc[0, "net_amount"] == pytest.approx(18.0)
    assert out.loc[1, "net_amount"] == pytest.approx(3.5)


def test_kg_line_is_rounded_to_cents() -> None:
    frame = pd.DataFrame(
        {"quantity": [0.35], "unit_price": [5.99], "discount_rate": [0.0]}
    )
    out = with_amounts(frame)
    assert out.loc[0, "gross_amount"] == pytest.approx(2.10)
    assert out.loc[0, "net_amount"] == pytest.approx(2.10)


def test_kpis_count_tickets_not_lines(fact: pd.DataFrame) -> None:
    result = kpis(fact)
    assert result == {
        "revenue": 32.0,
        "tickets": 2,
        "avg_ticket": 16.0,
        "units": 4.0,
        "discount": 2.0,
    }


def test_category_filter_keeps_the_shared_ticket(fact: pd.DataFrame) -> None:
    bebidas = filter_fact(fact, date(2026, 1, 1), date(2026, 1, 31), category="Bebidas")
    result = kpis(bebidas)
    assert result["revenue"] == 4.0
    assert result["tickets"] == 1
    assert result["units"] == 1.0


def test_period_week_collapses_the_sample(fact: pd.DataFrame) -> None:
    daily = sales_by_period(fact, "day")
    weekly = sales_by_period(fact, "week")
    monthly = sales_by_period(fact, "month")
    assert list(daily["revenue"]) == [22.0, 10.0]
    assert len(weekly) == 1
    assert weekly.loc[0, "revenue"] == pytest.approx(32.0)
    assert len(monthly) == 1
    assert monthly.loc[0, "period"] == date(2026, 1, 1)


def test_rankings(fact: pd.DataFrame) -> None:
    categories = sales_by_category(fact)
    stores = sales_by_store(fact)
    products = top_products(fact, limit=1)
    assert list(categories["category"]) == ["Mercearia", "Bebidas"]
    assert list(stores["short_name"]) == ["Centro", "Batel"]
    assert products.loc[0, "product_name"] == "Arroz"
    assert products.loc[0, "revenue"] == pytest.approx(28.0)


def test_empty_fact_returns_zero_kpis() -> None:
    empty = pd.DataFrame(
        columns=[
            "sale_id",
            "sale_date",
            "store_id",
            "category",
            "net_amount",
            "quantity",
            "discount_amount",
        ]
    )
    assert kpis(empty)["tickets"] == 0
    assert sales_by_period(empty, "day").empty


def test_unknown_granularity_is_rejected(fact: pd.DataFrame) -> None:
    with pytest.raises(ValueError):
        sales_by_period(fact, "hour")
