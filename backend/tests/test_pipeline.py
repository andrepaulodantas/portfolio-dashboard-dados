from datetime import date

from aurora.pipeline import run


def test_pipeline_publishes_parquet_and_duckdb(tmp_path) -> None:
    summary = run(
        start=date(2026, 4, 1),
        end=date(2026, 4, 4),
        seed=42,
        directory=tmp_path,
    )
    assert summary["rows"] > 100
    assert float(summary["revenue"]) > 0
    assert (tmp_path / "warehouse" / "aurora.duckdb").is_file()
    assert (tmp_path / "curated" / "fact_sales.parquet").is_file()
    assert (tmp_path / "raw" / "sales.parquet").is_file()
    assert (tmp_path / "curated" / "dim_product.parquet").is_file()
    assert (tmp_path / "curated" / "dim_store.parquet").is_file()
