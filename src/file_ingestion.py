import shutil

import pandas as pd
from pathlib import Path
import shutil
from src.logger import get_logger
from datetime import datetime

input_csv_files: list[Path] = []

logger = get_logger(__name__)

# This function is expecting all inbound files will be followed CSV format
def read_files(input_file_path: Path) -> tuple[pd.DataFrame, list[Path]]:

    input_file_path.mkdir( parents=True, exist_ok=True )
    input_csv_files = sorted(input_file_path.glob('*.csv')) # based on the sample data files given, assuming that only CSV file will be available in the source folder

    if not input_csv_files:
        logger.info("No valid CSV files found")
        return pd.DataFrame(), []

    dataframes = []

    for file_path in input_csv_files:
        df = pd.read_csv(file_path, dtype=str)
        df["_source_file"] = str(file_path)
        dataframes.append(df)

    combined_df = pd.concat(dataframes, ignore_index=True)
    return combined_df, input_csv_files

def archive_files(file_paths: list[Path], archive_dir: Path) -> bool:
    if not file_paths or not archive_dir:
        return False

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    archive_dir.mkdir(parents=True, exist_ok=True)

    for file_path in file_paths:

        new_file_name = f"{file_path.stem}_{timestamp}_{file_path.suffix}"
        destination_path = archive_dir / new_file_name
        shutil.move(file_path, destination_path)
        return True
