# Membership Applications Pipeline

A batch ETL pipeline that ingests membership application CSV files, cleans and validates records, generates membership IDs, writes separate successful and unsuccessful outputs, and archives source CSV files.

## Project structure

```text
Membership_Pipeline/
├── main.py                  # Standalone pipeline entry point
├── config/
│   └── settings.py          # Paths and business rules
├── src/
│   ├── file_ingestion.py    # Reads and archives CSV files
│   ├── logger.py            # Shared stdout logger
│   ├── membership_dag.py    # Hourly Apache Airflow DAG
│   ├── transformer.py       # Name parsing and date transformation
│   ├── validators.py        # Age, mobile, email, and name validation
│   └── writer.py            # CSV output and basic CSV sanitization
├── inbound/                 # Drop source CSV files here
├── outbound/                # Generated successful/unsuccessful CSV files
└── archive/                 # Timestamped copies of processed source files
```

## Module overview

- **`main.py`**: Runs extraction, transformation, validation, output, and archive steps in sequence. It processes files only when at least one CSV is found.
- **`config/settings.py`**: Defines default folders and business rules. Paths can be overridden with environment variables.
- **`src/file_ingestion.py`**:
  - Reads every `*.csv` file in the inbound folder.
  - Combines files into one pandas DataFrame.
  - Adds `_source_file` for traceability.
  - Moves processed files to the archive with a timestamp suffix.
- **`src/transformer.py`**:
  - Splits names into `first_name` and `last_name`.
  - Removes configured name prefixes and suffixes.
  - Parses supported date formats into `_dob_dt`.
  - Creates the `birthday` field as `YYYYMMDD`.
  - Generates a membership ID from last name and birthday.
- **`src/validators.py`**:
  - Excludes records with missing/blank `name` or `first_name`.
  - Checks age using a fixed reference date of 1 January 2022.
  - Checks that mobile numbers contain exactly eight digits.
  - Checks that email addresses end in `.com` or `.net`.
  - Separates successful and unsuccessful records.
- **`src/writer.py`**:
  - Creates the outbound directory when needed.
  - Writes `successful_applications_<timestamp>.csv` and `unsuccessful_applications_<timestamp>.csv`.
  - Applies basic protection against spreadsheet formula prefixes.
- **`src/logger.py`**: Provides one shared logging setup for INFO-level messages to stdout.
- **`src/membership_dag.py`**: Defines an hourly Airflow DAG named `hourly_membership_applications`.

## Input data contract

Inbound CSV files must contain these columns:

| Column | Description |
|---|---|
| `name` | Full name; titles and configured suffixes are removed |
| `date_of_birth` | Date of birth in a supported format |
| `email` | Email address |
| `mobile_no` | Mobile number; exactly eight digits are required |

Supported date formats include:

- `YYYY-MM-DD`
- `YYYY/MM/DD`
- `DD-MM-YYYY`
- `MM/DD/YYYY`
- `DD/MM/YYYY`

CSV values are read as strings. One or more CSV files in `inbound/` are combined for each run.

## Business rules

- Reference age date: 1 January 2022
- Minimum age: older than 18 (a person must turn 19 by the reference date)
- Mobile number: exactly eight numeric digits after punctuation is removed
- Email domain: the lowercased address must end in `.com` or `.net`
- Name title prefixes: Mr, Mrs, Ms, Miss, Dr, Prof
- Name suffixes: Jr, Sr, II, III, IV, MD, DDS, PhD, DVM
- Membership ID: `<last_name_with_spaces_as_underscores>_<first_5_sha256_characters_of_birthday>`

These rules are configured in `config/settings.py`.

## Setup

### Prerequisites

- Python 3.10+ is recommended
- Apache Airflow 3.x for the DAG workflow
- An Airflow environment compatible with `airflow.providers.standard.operators.python.PythonOperator`

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If Airflow is not installed into the virtual environment, install the project dependencies before running the DAG.

## Configuration

Default paths are relative to the project root:

- `inbound/` — source files
- `outbound/` — generated files
- `archive/` — processed source files

Override paths through environment variables:

```powershell
$env:INPUT_DIR="C:\data\membership\inbound"
$env:OUTPUT_DIR="C:\data\membership\outbound"
$env:ARCHIVE_DIR="C:\data\membership\archive"
```

Environment variables are read when `config/settings.py` is imported.

## Run without Airflow

1. Create the inbound folder if it does not exist.
2. Place one or more CSV files in `inbound/`.
3. Run:

```powershell
python main.py
```

The standalone runner prints sample successful and unsuccessful records, writes timestamped CSV files to `outbound/`, and moves processed source files to `archive/`. If no CSV file is found, it exits without producing output.

## Run with Apache Airflow

Copy or connect the project folder to an Airflow DAG directory so `src/membership_dag.py` is discoverable. The DAG uses:

- DAG ID: `hourly_membership_applications`
- Schedule: `@hourly`
- Start date: 1 January 2022
- Catchup: disabled
- Maximum active runs: 1
- Retries: 2
- Retry delay: 5 minutes

Example local setup:

```powershell
$env:AIRFLOW_HOME="$PWD\airflow"
airflow db migrate
airflow dags list
airflow dags test hourly_membership_applications 2026-12-05T13:00:00
```

The project may also be placed in `AIRFLOW_HOME/dags/` or configured with an environment-specific DAG folder. Importing the project must allow `config` and `src` to resolve from its parent directory.

For a running Airflow instance, enable the DAG in the UI and place new CSV files in the configured inbound folder. The DAG run will:

1. Read and combine inbound CSV files.
2. Transform names and dates.
3. Split records into successful and unsuccessful groups.
4. Write both groups to the outbound folder.
5. Archive source files only after the output write succeeds.

## Output files

Successful records contain:

```text
first_name, last_name, birthday, email, mobile_no, above_18, membership_id
```

Unsuccessful records contain:

```text
first_name, last_name, birthday, email, mobile_no, above_18
```

Filenames include a second-level timestamp:

```text
successful_applications_YYYYMMDD-HHMMSS.csv
unsuccessful_applications_YYYYMMDD-HHMMSS.csv
```

Archived source files use:

```text
<original-name>_YYYYMMDD-HHMMSS.csv
```

## DAG and pipeline behavior

- Runs do not overlap because `max_active_runs=1` is configured.
- A run with no inbound CSV files exits successfully and leaves no new outputs.
- Source files are archived after a successful output write.
- The standalone runner and Airflow DAG share the same settings, validation, transformation, and writer functions.
- The Airflow DAG currently uses one Python task for the complete batch rather than separate extract, transform, validate, and load tasks.

## Troubleshooting

- **No output generated**: Verify that files have a `.csv` extension and are in `INPUT_DIR`.
- **Missing-column error**: Ensure the input includes `name`, `date_of_birth`, `email`, and `mobile_no`.
- **DAG import error**: Start Airflow with the project parent directory on `PYTHONPATH`, or copy/symlink the project into the configured DAG directory.
- **Airflow provider error**: Install the standard provider or use the PythonOperator import compatible with the installed Airflow version.
- **Data is split as unsuccessful**: Review blank names, invalid date values, age, the eight-digit mobile requirement, and `.com`/`.net` email suffixes.

## Known implementation notes

- `sanitize_csv` currently prefixes dangerous spreadsheet values with a log but does not quote or alter them; it should not be treated as complete formula-injection mitigation. This can be extended to cover more scenarios based on the requirements


