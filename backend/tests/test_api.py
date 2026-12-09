from datetime import date

import pytest
from fastapi.testclient import TestClient

from aurora.api.main import create_app
from aurora.api.queries import Filters, kpis as sql_kpis
from aurora.api.queries import sales_by_category as sql_by_category
from aurora.api.queries import sales_by_period as sql_by_period
from aurora.api.queries import sales_by_store as sql_by_store
from aurora.api.queries import top_products as sql_top
from aurora.load import publish
from aurora.transform import (
    kpis,
    sales_by_category,
    sales_by_period,
    sales_by_store,
    top_products,
)


@pytest.fixture
def client(tmp_path, extract, fact, monkeypatch):
    publish(extract.sales, extract.products, extract.stores, fact, tmp_path)
    monkeypatch.setenv("AURORA_DATA_DIR", str(tmp_path))
    return TestClient(create_app())


def test_health_and_root(client: TestClient) -> None:
    assert client.get("/api/health").json() == {"status": "ok"}
    assert client.get("/").json()["name"] == "Aurora Vendas"


def test_kpis_match_the_sample(client: TestClient) -> None:
    response = client.get("/api/kpis", params={"start": "2026-01-01", "end": "2026-01-31"})
    assert response.status_code == 200
    assert response.json() == {
        "revenue": 32.0,
        "tickets": 2,
        "avg_ticket": 16.0,
        "units": 4.0,
        "discount": 2.0,
    }


def test_sql_aggregates_match_pandas(tmp_path, extract, fact) -> None:
    database = publish(extract.sales, extract.products, extract.stores, fact, tmp_path)
    filters = Filters(start=date(2026, 1, 1), end=date(2026, 1, 31))
    assert sql_kpis(filters, database)["revenue"] == kpis(fact)["revenue"]
    assert sql_kpis(filters, database)["tickets"] == kpis(fact)["tickets"]

    daily = sales_by_period(fact, "day")
    sql_daily = sql_by_period(filters, "day", database)
    assert [row["revenue"] for row in sql_daily] == list(daily["revenue"])
    assert sql_daily[0]["period"] == "2026-01-02"

    weekly = sql_by_period(filters, "week", database)
    assert len(weekly) == 1
    assert weekly[0]["revenue"] == sales_by_period(fact, "week").loc[0, "revenue"]

    sql_categories = sql_by_category(filters, database)
    assert [row["category"] for row in sql_categories] == list(sales_by_category(fact)["category"])

    sql_stores = sql_by_store(filters, database)
    assert [row["short_name"] for row in sql_stores] == list(sales_by_store(fact)["short_name"])

    ranking = sql_top(filters, 1, database)
    assert ranking[0]["product_name"] == top_products(fact, 1).loc[0, "product_name"]


def test_category_and_store_filters(client: TestClient) -> None:
    bebidas = client.get(
        "/api/kpis",
        params={"start": "2026-01-01", "end": "2026-01-31", "category": "Bebidas"},
    )
    assert bebidas.json()["revenue"] == 4.0
    centro = client.get(
        "/api/sales/by-store",
        params={"start": "2026-01-01", "end": "2026-01-31", "store_id": 1},
    )
    body = centro.json()
    assert len(body) == 1
    assert body[0]["short_name"] == "Centro"
    assert body[0]["revenue"] == 22.0


def test_top_products_and_meta(client: TestClient) -> None:
    ranking = client.get(
        "/api/products/top",
        params={"start": "2026-01-01", "end": "2026-01-31", "limit": 1},
    )
    assert ranking.json()[0]["product_name"] == "Arroz"
    meta = client.get("/api/meta").json()
    assert meta["min_date"] == "2026-01-02"
    assert meta["max_date"] == "2026-01-03"
    assert meta["categories"] == ["Bebidas", "Mercearia"]
    assert meta["products"] == 2
    assert meta["rows"] == 3
    assert {store["city"] for store in meta["stores"]} == {"Niterói", "Curitiba"}


def test_inverted_range_is_400(client: TestClient) -> None:
    response = client.get("/api/kpis", params={"start": "2026-02-01", "end": "2026-01-01"})
    assert response.status_code == 400


def test_outside_range_is_empty(client: TestClient) -> None:
    response = client.get("/api/sales/by-category", params={"start": "2025-01-01", "end": "2025-01-31"})
    assert response.status_code == 200
    assert response.json() == []
    kpis_response = client.get("/api/kpis", params={"start": "2025-01-01", "end": "2025-01-31"})
    assert kpis_response.json()["revenue"] == 0.0


def test_missing_database_is_503(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("AURORA_DATA_DIR", str(tmp_path))
    client = TestClient(create_app())
    assert client.get("/api/health").status_code == 200
    response = client.get("/api/kpis", params={"start": "2026-01-01", "end": "2026-01-31"})
    assert response.status_code == 503
    assert "pipeline" in response.json()["detail"]
