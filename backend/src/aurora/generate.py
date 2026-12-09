"""Gerador sintético de cupons do Mercadinho Aurora.

Cada cupom reúne de um a cinco itens. O volume diário sobe no fim de semana,
na virada do mês (efeito de pagamento) e ao longo do semestre. Bebidas pesam
mais no verão; padaria e hortifruti, no fim de semana. Às quartas, mercearia
e limpeza entram em promoção com desconto de 8%.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd

from aurora.catalog import PRODUCTS, STORES, Product, products_frame, stores_frame
from aurora.schema import RAW_COLUMNS


@dataclass
class Extract:
    sales: pd.DataFrame
    products: pd.DataFrame
    stores: pd.DataFrame


def seasonal_factor(category: str, month: int, weekend: bool) -> float:
    factor = 1.0
    if category == "Bebidas" and month in (1, 2, 3):
        factor *= 1.4
    if category == "Hortifruti" and weekend:
        factor *= 1.3
    if category == "Padaria":
        factor *= 1.35 if weekend else 1.1
    if category == "Laticínios" and month in (6, 7):
        factor *= 1.15
    return factor


def expected_tickets(traffic: float, day: date, start: date) -> float:
    """Média de cupons de uma loja num dia, antes do sorteio de Poisson."""
    base = 26.0 * traffic
    if day.weekday() >= 5:
        base *= 1.38
    if day.day <= 4 or day.day >= 28:
        base *= 1.18
    elapsed = (day - start).days
    base *= 1 + 0.08 * (elapsed / 181)
    return base


def _daterange(start: date, end: date) -> list[date]:
    days = (end - start).days
    return [start + timedelta(days=offset) for offset in range(days + 1)]


def _quantity(rng: np.random.Generator, product: Product) -> float:
    if product.sold_by == "kg":
        return float(np.round(rng.uniform(0.30, 2.40), 2))
    return float(rng.integers(1, 5))


def _discount(rng: np.random.Generator, category: str, weekday: int) -> float:
    if weekday == 2 and category in {"Mercearia", "Limpeza"} and rng.random() < 0.55:
        return 0.08
    if rng.random() < 0.07:
        return 0.05
    return 0.0


def _weights(day: date) -> np.ndarray:
    weekend = day.weekday() >= 5
    weights = np.array(
        [
            product.popularity * seasonal_factor(product.category, day.month, weekend)
            for product in PRODUCTS
        ],
        dtype=np.float64,
    )
    total = weights.sum()
    return weights / total


def generate(seed: int, start: date, end: date) -> Extract:
    if start > end:
        raise ValueError("data inicial depois da data final")

    rng = np.random.default_rng(seed)
    rows: list[tuple[object, ...]] = []
    line_id = 1
    sale_id = 1

    for store in STORES:
        for current in _daterange(start, end):
            lam = expected_tickets(store.traffic, current, start)
            n_tickets = int(rng.poisson(lam))
            probs = _weights(current)
            for _ in range(n_tickets):
                n_items = int(rng.integers(1, 6))
                picks = rng.choice(len(PRODUCTS), size=n_items, replace=False, p=probs)
                for index in np.atleast_1d(picks):
                    product = PRODUCTS[int(index)]
                    price = round(product.unit_price * (1 + store.price_delta), 2)
                    rows.append(
                        (
                            line_id,
                            sale_id,
                            current,
                            store.store_id,
                            product.product_id,
                            _quantity(rng, product),
                            price,
                            _discount(rng, product.category, current.weekday()),
                        )
                    )
                    line_id += 1
                sale_id += 1

    sales = pd.DataFrame(rows, columns=RAW_COLUMNS)
    if not sales.empty:
        sales["sale_date"] = pd.to_datetime(sales["sale_date"])
    return Extract(sales=sales, products=products_frame(), stores=stores_frame())
