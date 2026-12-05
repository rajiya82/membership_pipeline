from pathlib import Path

import pandas as pd

from src.file_ingestion import archive_files, read_files


def test_read_files_returns_empty_when_directory_has_no_csv(tmp_path: Path) -> None:
    dataframe, files = read_files(tmp_path)

    assert dataframe.empty
    assert files == []


def test_read_files_combines_csv_files_and_adds_source(tmp_path: Path) -> None:
    (tmp_path / "a.csv").write_text("name,mobile_no\nAlice,12345678\n", encoding="utf-8")
    (tmp_path / "b.csv").write_text("name,mobile_no\nBob,87654321\n", encoding="utf-8")

    dataframe, files = read_files(tmp_path)

    assert isinstance(dataframe, pd.DataFrame)
    assert len(dataframe) == 2
    assert "_source_file" in dataframe.columns
    assert len(files) == 2


def test_archive_files_moves_source_and_returns_true(tmp_path: Path) -> None:
    source_dir = tmp_path / "inbound"
    archive_dir = tmp_path / "archive"
    source_dir.mkdir()
    source_file = source_dir / "applications.csv"
    source_file.write_text("name\nAlice\n", encoding="utf-8")

    result = archive_files([source_file], archive_dir)

    assert result is True
    assert not source_file.exists()
    assert len(list(archive_dir.glob("applications_*.csv"))) == 1


def test_archive_files_returns_false_for_empty_list(tmp_path: Path) -> None:
    assert archive_files([], tmp_path / "archive") is False
