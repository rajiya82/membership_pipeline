import uuid
from datetime import datetime
from pathlib import Path
import pandas as pd
from config.settings import DANGEROUS_PREFIX
from src.logger import get_logger


logger = get_logger(__name__)

def sanitize_csv(df: pd.DataFrame) -> pd.DataFrame:
    """Copy a DataFrame and inspect string values for dangerous prefixes.

    Args:
        df (pd.DataFrame): DataFrame to sanitize.

    Returns:
        pd.DataFrame: Sanitized DataFrame copy.
    """
    """Copy a DataFrame and inspect string values for dangerous prefixes.

    Args:
        df (pd.DataFrame): DataFrame to sanitize.

    Returns:
        pd.DataFrame: Sanitized DataFrame copy.
    """
    df = df.copy()

    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].apply(lambda val: f'{val}' if isinstance(val, str) and val.startswith(DANGEROUS_PREFIX) else val)

    return df

def write_output(
        successful_df: pd.DataFrame,
        unsuccessful_df: pd.DataFrame,
        output_path: Path,
        timestamp: str | None = None,
) -> None:
    """Write successful and unsuccessful application CSV files.

    Args:
        successful_df (pd.DataFrame): Successful application records.
        unsuccessful_df (pd.DataFrame): Unsuccessful application records.
        output_path (Path): Destination directory for CSV files.
        timestamp (str | None): Optional filename timestamp.

    Returns:
        None
    """

    output_path.mkdir(parents=True, exist_ok=True)

    batch_timestamp = timestamp or datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_suffix = uuid.uuid4().hex[:6]
    batch_tag = f"{batch_timestamp}_{unique_suffix}"

    clean_successful_df = sanitize_csv(successful_df)
    clean_unsuccessful_df = sanitize_csv(unsuccessful_df)

    clean_successful_df.to_csv(output_path / f"successful_applications_{batch_tag}.csv", index=False)
    clean_unsuccessful_df.to_csv(output_path / f"unsuccessful_applications_{batch_tag}.csv", index=False)

    logger.info(f"Successful applications written to {output_path}. Number of successful applications: {len(clean_successful_df)}")
    logger.info(f"Unsuccessful applications written to {output_path}. Number of unsuccessful applications: {len(clean_unsuccessful_df)}")
