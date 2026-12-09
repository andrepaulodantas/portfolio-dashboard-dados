"""Orquestra geração, qualidade, transformação e carga."""

from __future__ import annotations

import argparse
import sys
import time
from datetime import date
from pathlib import Path

from aurora.config import DEFAULT_END, DEFAULT_SEED, DEFAULT_START, data_dir
from aurora.generate import generate
from aurora.load import publish
from aurora.quality import QualityError, check_curated, check_raw
from aurora.transform import build_fact, kpis


def _brl(value: float) -> str:
    text = f"{value:,.2f}"
    return "R$ " + text.replace(",", "X").replace(".", ",").replace("X", ".")


def run(
    start: date = DEFAULT_START,
    end: date = DEFAULT_END,
    seed: int = DEFAULT_SEED,
    directory: Path | None = None,
) -> dict[str, object]:
    if start > end:
        raise ValueError("data inicial depois da data final")
    target = directory or data_dir()
    started = time.perf_counter()

    extract = generate(seed=seed, start=start, end=end)
    raw_report = check_raw(extract.sales, extract.products, extract.stores, start, end)
    if not raw_report.ok:
        raise QualityError(raw_report.failures)

    fact = build_fact(extract)
    curated_report = check_curated(fact)
    if not curated_report.ok:
        raise QualityError(curated_report.failures)

    database = publish(extract.sales, extract.products, extract.stores, fact, target)
    summary = kpis(fact)
    summary.update(
        {
            "rows": int(len(fact)),
            "start": start.isoformat(),
            "end": end.isoformat(),
            "seed": seed,
            "database": str(database),
            "curated": str(target / "curated" / "fact_sales.parquet"),
            "raw_checks": len(raw_report.checks),
            "curated_checks": len(curated_report.checks),
            "seconds": round(time.perf_counter() - started, 2),
        }
    )
    return summary


def _print_summary(summary: dict[str, object]) -> None:
    print("Mercadinho Aurora — pipeline")
    print(f"  período: {summary['start']} a {summary['end']}")
    print(f"  semente: {summary['seed']}")
    print(f"  linhas: {summary['rows']}")
    print(f"  cupons: {summary['tickets']}")
    print(f"  receita líquida: {_brl(float(summary['revenue']))}")
    print(f"  qualidade: {summary['raw_checks']} checagens no bruto, {summary['curated_checks']} no curado")
    print(f"  parquet: {summary['curated']}")
    print(f"  duckdb: {summary['database']}")
    print(f"  duração: {summary['seconds']}s")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pipeline de vendas do Mercadinho Aurora")
    parser.add_argument("--start", default=DEFAULT_START.isoformat(), help="data inicial, AAAA-MM-DD")
    parser.add_argument("--end", default=DEFAULT_END.isoformat(), help="data final, AAAA-MM-DD")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--data-dir", default=None, help="pasta de saída; padrão: backend/data")
    args = parser.parse_args(argv)
    try:
        start = date.fromisoformat(args.start)
        end = date.fromisoformat(args.end)
    except ValueError:
        print("Datas devem estar no formato AAAA-MM-DD.", file=sys.stderr)
        return 2
    directory = Path(args.data_dir) if args.data_dir else None
    try:
        summary = run(start=start, end=end, seed=args.seed, directory=directory)
    except (QualityError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    _print_summary(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
