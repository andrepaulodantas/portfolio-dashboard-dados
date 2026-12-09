from datetime import date

from aurora.catalog import PRODUCTS, STORES
from aurora.generate import expected_tickets, generate, seasonal_factor
from aurora.quality import check_raw


def test_summer_drinks_and_weekend_bakery() -> None:
    assert seasonal_factor("Bebidas", 1, False) > seasonal_factor("Bebidas", 6, False)
    assert seasonal_factor("Padaria", 6, True) > seasonal_factor("Padaria", 6, False)
    assert seasonal_factor("Mercearia", 5, True) == 1.0


def test_weekend_expects_more_tickets_than_a_tuesday() -> None:
    start = date(2026, 1, 1)
    tuesday = date(2026, 1, 6)
    saturday = date(2026, 1, 10)
    assert expected_tickets(1.0, saturday, start) > expected_tickets(1.0, tuesday, start)


def test_generation_is_deterministic_and_referential() -> None:
    start, end = date(2026, 1, 1), date(2026, 1, 14)
    first = generate(seed=42, start=start, end=end)
    second = generate(seed=42, start=start, end=end)
    other = generate(seed=7, start=start, end=end)
    assert first.sales.equals(second.sales)
    assert not first.sales.equals(other.sales)
    assert set(first.sales["store_id"]).issubset({store.store_id for store in STORES})
    assert set(first.sales["product_id"]).issubset({product.product_id for product in PRODUCTS})
    assert first.sales["line_id"].is_unique
    assert first.sales["sale_id"].nunique() < len(first.sales)
    discounts = set(first.sales["discount_rate"].unique())
    assert discounts.issubset({0.0, 0.05, 0.08})
    assert 0.08 in discounts
    report = check_raw(first.sales, first.products, first.stores, start, end)
    assert report.ok


def test_catalog_covers_eight_stores_and_six_categories() -> None:
    frame = generate(seed=1, start=date(2026, 3, 2), end=date(2026, 3, 2))
    assert len(frame.stores) == 8
    assert set(frame.products["category"]) == {
        "Mercearia",
        "Bebidas",
        "Hortifruti",
        "Limpeza",
        "Padaria",
        "Laticínios",
    }
