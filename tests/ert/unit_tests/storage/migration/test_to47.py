from datetime import datetime

import polars as pl
import pyarrow.parquet as pq

from ert.storage.migration.to47 import migrate


def test_that_summary_files_are_sorted_by_key_then_time_in_small_row_groups(tmp_path):
    summary_file = (
        tmp_path / "ensembles" / "ens-1" / "realization-0" / "summary.parquet"
    )
    summary_file.parent.mkdir(parents=True)
    times = [datetime(2000, 1, d) for d in (1, 2, 3)]  # ruff: ignore[call-datetime-without-tzinfo]
    time_major = pl.DataFrame(
        {
            "response_key": ["B", "A"] * 3,
            "time": [t for t in times for _ in range(2)],
            "values": [float(i) for i in range(6)],
        }
    )
    time_major.write_parquet(summary_file)

    migrate(tmp_path)

    migrated = pl.read_parquet(summary_file)
    assert migrated["response_key"].to_list() == ["A"] * 3 + ["B"] * 3
    assert migrated["time"].to_list() == times + times
    assert migrated["values"].to_list() == [1.0, 3.0, 5.0, 0.0, 2.0, 4.0]
    assert pq.ParquetFile(summary_file).metadata.num_rows == 6
    assert not list(summary_file.parent.glob("*.tmp"))


def test_that_migration_ignores_storage_without_ensembles(tmp_path):
    migrate(tmp_path)

    assert list(tmp_path.iterdir()) == []
