from datetime import datetime
from pathlib import Path
import pandas as pd
from src.logger import get_logger
from config.settings import DANGEROUS_PREFIX


logger = get_logger(__name__)

def sanitize_csv(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].apply(lambda val: f'{val}' if isinstance(val, str) and val.startswith(DANGEROUS_PREFIX) else val)

    return df


def write_output(
        successful_df: pd.DataFrame,
        unsuccessful_df: pd.DataFrame,
        output_path: Path,
        times_tamp: str = None,
) -> None:

    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = times_tamp or datetime.now().strftime("%Y%m%d-%H%M%S")

    clean_successful_df = sanitize_csv(successful_df)
    clean_unsuccessful_df = sanitize_csv(unsuccessful_df)

    clean_successful_df.to_csv(output_path / f"successful_applications_{timestamp}.csv", index=False)
    clean_unsuccessful_df.to_csv(output_path / f"unsuccessful_applications_{timestamp}.csv", index=False)

    logger.info(f"Successful applications written to {output_path}. Number of successful applications: {len(clean_successful_df)}")
    logger.info(f"Unsuccessful applications written to {output_path}. Number of unsuccessful applications: {len(clean_successful_df)}")
