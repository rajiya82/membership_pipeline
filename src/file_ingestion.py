
import pandas as pd
from pathlib import Path

# This function is expecting all inbound files will be followed CSV format
def read_files(input_file_path: Path) -> tuple[pd.DataFrame, list[Path]]:

    input_file_path.mkdir( parents=True, exist_ok=True )
    input_csv_files = sorted(input_file_path.glob('*.csv'))

    if not input_csv_files:
        return pd.dataframe(), []

    dataframes = []

    for file_path in input_csv_files:
        df = pd.read_csv(file_path, dtype=str)
        df["_source_file"] = str(file_path)
        dataframes.append(df)

    combined_df = pd.concat(dataframes, ignore_index=True)
    return combined_df, input_csv_files