"""API de leitura. Não grava venda: só agrega o que o pipeline publicou."""

from __future__ import annotations

from datetime import date
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from aurora import __version__
from aurora.api.queries import (
    DatabaseMissing,
    Filters,
    kpis,
    meta,
    sales_by_category,
    sales_by_period,
    sales_by_store,
    top_products,
)


class StoreOut(BaseModel):
    store_id: int
    store_name: str
    short_name: str
    city: str
    state: str


class MetaOut(BaseModel):
    min_date: date
    max_date: date
    categories: list[str]
    stores: list[StoreOut]
    products: int
    rows: int


class KpiOut(BaseModel):
    revenue: float
    tickets: int
    avg_ticket: float
    units: float
    discount: float


class PeriodOut(BaseModel):
    period: date
    revenue: float
    units: float
    tickets: int


class CategoryOut(BaseModel):
    category: str
    revenue: float
    units: float
    tickets: int


class StoreSalesOut(BaseModel):
    store_id: int
    store_name: str
    short_name: str
    city: str
    state: str
    revenue: float
    units: float
    tickets: int


class ProductOut(BaseModel):
    product_id: int
    product_name: str
    category: str
    revenue: float
    units: float
    tickets: int


def _filters(
    start: date,
    end: date,
    category: str | None,
    store_id: int | None,
) -> Filters:
    if start > end:
        raise HTTPException(status_code=400, detail="start deve ser anterior ou igual a end")
    if category is not None and category.strip() == "":
        category = None
    return Filters(start=start, end=end, category=category, store_id=store_id)


def _call(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except DatabaseMissing as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def create_app() -> FastAPI:
    app = FastAPI(
        title="Aurora Vendas",
        summary="API de leitura das vendas do Mercadinho Aurora",
        version=__version__,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["GET"],
        allow_headers=["*"],
    )

    @app.get("/")
    def root() -> dict[str, str]:
        return {"name": "Aurora Vendas", "docs": "/docs", "health": "/api/health"}

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/meta", response_model=MetaOut)
    def read_meta() -> dict[str, object]:
        return _call(meta)

    @app.get("/api/kpis", response_model=KpiOut)
    def read_kpis(
        start: date = Query(...),
        end: date = Query(...),
        category: str | None = None,
        store_id: int | None = None,
    ) -> dict[str, object]:
        return _call(kpis, _filters(start, end, category, store_id))

    @app.get("/api/sales/by-period", response_model=list[PeriodOut])
    def read_by_period(
        start: date = Query(...),
        end: date = Query(...),
        granularity: Literal["day", "week", "month"] = "day",
        category: str | None = None,
        store_id: int | None = None,
    ) -> list[dict[str, object]]:
        return _call(
            sales_by_period,
            _filters(start, end, category, store_id),
            granularity,
        )

    @app.get("/api/sales/by-category", response_model=list[CategoryOut])
    def read_by_category(
        start: date = Query(...),
        end: date = Query(...),
        category: str | None = None,
        store_id: int | None = None,
    ) -> list[dict[str, object]]:
        return _call(sales_by_category, _filters(start, end, category, store_id))

    @app.get("/api/sales/by-store", response_model=list[StoreSalesOut])
    def read_by_store(
        start: date = Query(...),
        end: date = Query(...),
        category: str | None = None,
        store_id: int | None = None,
    ) -> list[dict[str, object]]:
        return _call(sales_by_store, _filters(start, end, category, store_id))

    @app.get("/api/products/top", response_model=list[ProductOut])
    def read_top_products(
        start: date = Query(...),
        end: date = Query(...),
        limit: int = Query(10, ge=1, le=50),
        category: str | None = None,
        store_id: int | None = None,
    ) -> list[dict[str, object]]:
        return _call(top_products, _filters(start, end, category, store_id), limit)

    return app


app = create_app()
