from __future__ import annotations

from pathlib import Path

import polars as pl

info = "Sort summary responses by key then time in small parquet row groups"

_ROW_GROUP_SIZE = 16384


def migrate(path: Path) -> None:
    for summary_file in path.glob("ensembles/*/realization-*/summary.parquet"):
        data = pl.read_parquet(summary_file).sort(["response_key", "time"])
        temporary_file = summary_file.with_suffix(".parquet.tmp")
        data.write_parquet(temporary_file, row_group_size=_ROW_GROUP_SIZE)
        Path(temporary_file).replace(summary_file)
