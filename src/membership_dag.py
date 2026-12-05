from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator

from config.settings import ARCHIVE_DIR, INPUT_DIR, OUTPUT_DIR
from src.file_ingestion import archive_files, read_files
from src.logger import get_logger
from src.transformer import apply_transformation
from src.validators import validate_and_split
from src.writer import write_output

logger = get_logger(__name__)

default_args = {
    "owner": "data_engineering",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


def run_membership_etl(**context) -> None:
    """Execute the end-to-end hourly membership batch pipeline."""
    # Use Airflow's logical execution timestamp for deterministic output filenames
    exec_ts = context["ts_nodash"]

    # 1. Extract
    raw_df, ingested_files = read_files(INPUT_DIR)

    logger.info(f' TEST : {INPUT_DIR}')

    if raw_df.empty:
        logger.info("No records to process this hour. Exiting cleanly.")
        return

    # 2. Transform
    transformed_df = apply_transformation(raw_df)

    # 3. Validate & Enrich
    successful_df, unsuccessful_df = validate_and_split(transformed_df)

    # 4. Load
    write_output(
        successful_df=successful_df,
        unsuccessful_df=unsuccessful_df,
        output_path=OUTPUT_DIR
    )

    # 5. Archive raw files after successful write
    archive_files(ingested_files, ARCHIVE_DIR)


with DAG(
    dag_id="hourly_membership_applications",
    default_args=default_args,
    description="Hourly ETL pipeline to process and validate e-commerce membership applications",
    schedule="@hourly",
    start_date=datetime(2022, 1, 1),
    catchup=False,
    max_active_runs=1,  # Prevent overlapping runs on the same incoming folder
    tags=["ecommerce", "membership", "etl"],
) as dag:

    process_applications_task = PythonOperator(
        task_id="process_membership_applications",
        python_callable=run_membership_etl,
    )


if __name__ == "__main__":
    dag.test()