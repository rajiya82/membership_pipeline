from pathlib import Path
import pandas as pd
from src.writer import sanitize_csv, write_output


def test_write_output_creates_both_csv_files(tmp_path: Path) -> None:
    successful = pd.DataFrame({"name": ["John Doe"]})
    unsuccessful = pd.DataFrame({"name": ["Jane Smith"]})

    write_output(successful, unsuccessful, tmp_path, timestamp="20260101_120000")

    successful_files = list(tmp_path.glob("successful_applications_*.csv"))
    unsuccessful_files = list(tmp_path.glob("unsuccessful_applications_*.csv"))
    assert len(successful_files) == 1
    assert len(unsuccessful_files) == 1
