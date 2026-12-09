"""Checagens de qualidade antes de publicar o banco analítico."""

from __future__ import annotations

from datetime import date

import pandas as pd

from aurora.schema import FACT_COLUMNS, PRODUCT_COLUMNS, RAW_COLUMNS, STORE_COLUMNS
from aurora.transform import monetary_columns


class QualityError(Exception):
    def __init__(self, failures: list[str]):
        self.failures = failures
        super().__init__("Checagens de qualidade falharam: " + "; ".join(failures))


class QualityReport:
    def __init__(self, name: str, failures: list[str], checks: list[str]):
        self.name = name
        self.failures = failures
        self.checks = checks

    @property
    def ok(self) -> bool:
        return not self.failures


def _missing(df: pd.DataFrame, columns: list[str]) -> list[str]:
    return [column for column in columns if column not in df.columns]


def check_raw(
    sales: pd.DataFrame,
    products: pd.DataFrame,
    stores: pd.DataFrame,
    start: date,
    end: date,
) -> QualityReport:
    checks = [
        "colunas obrigatórias",
        "extrato não vazio",
        "chaves preenchidas",
        "line_id único",
        "quantidade positiva",
        "preço positivo",
        "desconto no intervalo",
        "datas no período",
        "integridade referencial",
        "cadastro sem duplicata",
        "unidade de venda",
    ]
    failures: list[str] = []
    missing = _missing(sales, RAW_COLUMNS)
    missing += [f"produto.{column}" for column in _missing(products, PRODUCT_COLUMNS)]
    missing += [f"loja.{column}" for column in _missing(stores, STORE_COLUMNS)]
    if missing:
        failures.append("colunas ausentes: " + ", ".join(missing))
        return QualityReport("bruto", failures, checks)

    if sales.empty:
        failures.append("extrato de vendas vazio")
        return QualityReport("bruto", failures, checks)

    keys = ["line_id", "sale_id", "sale_date", "store_id", "product_id"]
    if sales[keys].isna().any().any():
        failures.append("há chaves nulas em vendas")
    if sales[["quantity", "unit_price", "discount_rate"]].isna().any().any():
        failures.append("quantidade, preço ou desconto nulos")
    if sales["line_id"].duplicated().any():
        failures.append("line_id duplicado")
    if (sales["quantity"] <= 0).any():
        failures.append("quantidade deve ser positiva")
    if (sales["unit_price"] <= 0).any() or (products["unit_price"] <= 0).any():
        failures.append("preço unitário deve ser positivo")
    if ((sales["discount_rate"] < 0) | (sales["discount_rate"] > 0.5)).any():
        failures.append("desconto fora do intervalo [0, 0.5]")

    normalized = pd.to_datetime(sales["sale_date"]).dt.normalize()
    if (normalized < pd.Timestamp(start)).any() or (normalized > pd.Timestamp(end)).any():
        failures.append("há datas fora do período")

    if not set(sales["product_id"]).issubset(set(products["product_id"])):
        failures.append("product_id sem cadastro")
    if not set(sales["store_id"]).issubset(set(stores["store_id"])):
        failures.append("store_id sem cadastro")
    if products["product_id"].duplicated().any() or products["sku"].duplicated().any():
        failures.append("produto duplicado no cadastro")
    if stores["store_id"].duplicated().any():
        failures.append("loja duplicada no cadastro")
    if not products["sold_by"].isin(["un", "kg"]).all():
        failures.append("sold_by deve ser un ou kg")

    return QualityReport("bruto", failures, checks)


def check_curated(fact: pd.DataFrame) -> QualityReport:
    checks = [
        "colunas do fato",
        "valores monetários",
        "receita não negativa",
        "dimensões preenchidas",
    ]
    failures: list[str] = []
    missing = _missing(fact, FACT_COLUMNS)
    if missing:
        failures.append("colunas ausentes: " + ", ".join(missing))
        return QualityReport("curado", failures, checks)
    if fact.empty:
        failures.append("fato de vendas vazio")
        return QualityReport("curado", failures, checks)

    gross, discount, net = monetary_columns(
        fact["quantity"], fact["unit_price"], fact["discount_rate"]
    )
    if (fact["gross_amount"] - gross).abs().max() > 0.001:
        failures.append("gross_amount não confere com quantidade × preço")
    if (fact["discount_amount"] - discount).abs().max() > 0.001:
        failures.append("discount_amount não confere com a taxa")
    if (fact["net_amount"] - net).abs().max() > 0.001:
        failures.append("net_amount não confere com bruto menos desconto")
    if (fact["net_amount"] < -0.001).any():
        failures.append("receita líquida negativa")
    names = ["store_name", "product_name", "category", "short_name"]
    if fact[names].isna().any().any():
        failures.append("dimensões nulas no fato")

    return QualityReport("curado", failures, checks)
