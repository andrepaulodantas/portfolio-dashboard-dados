from datetime import date

import pytest

from aurora.quality import QualityError, check_curated, check_raw
from aurora.transform import build_fact


def test_sample_passes_raw_and_curated(extract, fact) -> None:
    raw = check_raw(extract.sales, extract.products, extract.stores, date(2026, 1, 1), date(2026, 1, 31))
    curated = check_curated(fact)
    assert raw.ok
    assert curated.ok
    assert "quantidade positiva" in raw.checks


def test_negative_quantity_fails(extract) -> None:
    broken = extract.sales.copy()
    broken.loc[0, "quantity"] = 0
    report = check_raw(
        broken, extract.products, extract.stores, date(2026, 1, 1), date(2026, 1, 31)
    )
    assert not report.ok
    assert any("quantidade deve ser positiva" in item for item in report.failures)


def test_unknown_store_fails(extract) -> None:
    broken = extract.sales.copy()
    broken.loc[0, "store_id"] = 99
    report = check_raw(
        broken, extract.products, extract.stores, date(2026, 1, 1), date(2026, 1, 31)
    )
    assert any("store_id sem cadastro" in item for item in report.failures)


def test_curated_rejects_a_tampered_net_amount(fact) -> None:
    tampered = fact.copy()
    tampered.loc[0, "net_amount"] = 1.0
    report = check_curated(tampered)
    assert any("net_amount" in item for item in report.failures)


def test_quality_error_lists_failures() -> None:
    error = QualityError(["line_id duplicado"])
    assert error.failures == ["line_id duplicado"]
    with pytest.raises(QualityError):
        raise error
