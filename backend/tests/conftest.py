"""Extrato pequeno com valores fechados, compartilhado pelos testes."""

from __future__ import annotations

import pandas as pd
import pytest

from aurora.generate import Extract
from aurora.transform import build_fact


@pytest.fixture
def extract() -> Extract:
    sales = pd.DataFrame(
        [
            {
                "line_id": 1,
                "sale_id": 1,
                "sale_date": "2026-01-02",
                "store_id": 1,
                "product_id": 1,
                "quantity": 2,
                "unit_price": 10.0,
                "discount_rate": 0.1,
            },
            {
                "line_id": 2,
                "sale_id": 1,
                "sale_date": "2026-01-02",
                "store_id": 1,
                "product_id": 2,
                "quantity": 1,
                "unit_price": 4.0,
                "discount_rate": 0.0,
            },
            {
                "line_id": 3,
                "sale_id": 2,
                "sale_date": "2026-01-03",
                "store_id": 2,
                "product_id": 1,
                "quantity": 1,
                "unit_price": 10.0,
                "discount_rate": 0.0,
            },
        ]
    )
    products = pd.DataFrame(
        [
            {
                "product_id": 1,
                "sku": "MER-1",
                "product_name": "Arroz",
                "category": "Mercearia",
                "unit_price": 10.0,
                "sold_by": "un",
            },
            {
                "product_id": 2,
                "sku": "BEB-1",
                "product_name": "Água",
                "category": "Bebidas",
                "unit_price": 4.0,
                "sold_by": "un",
            },
        ]
    )
    stores = pd.DataFrame(
        [
            {
                "store_id": 1,
                "store_name": "Aurora Centro",
                "short_name": "Centro",
                "city": "Niterói",
                "state": "RJ",
                "region": "Sudeste",
            },
            {
                "store_id": 2,
                "store_name": "Aurora Batel",
                "short_name": "Batel",
                "city": "Curitiba",
                "state": "PR",
                "region": "Sul",
            },
        ]
    )
    return Extract(sales=sales, products=products, stores=stores)


@pytest.fixture
def fact(extract: Extract) -> pd.DataFrame:
    return build_fact(extract)
