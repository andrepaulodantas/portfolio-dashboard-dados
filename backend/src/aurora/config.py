"""Caminhos do projeto e parâmetros padrão da série."""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

DEFAULT_START = date(2026, 1, 1)
DEFAULT_END = date(2026, 6, 30)
DEFAULT_SEED = 42


def data_dir() -> Path:
    """Diretório de dados. `AURORA_DATA_DIR` vence a descoberta pelo pacote."""
    override = os.environ.get("AURORA_DATA_DIR")
    if override:
        return Path(override)
    here = Path(__file__).resolve()
    for parent in here.parents:
        marker = parent / "pyproject.toml"
        package = parent / "src" / "aurora"
        if marker.is_file() and package.is_dir():
            return parent / "data"
    return Path.cwd() / "data"


def warehouse_path() -> Path:
    return data_dir() / "warehouse" / "aurora.duckdb"
