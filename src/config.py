"""
config.py
=========
Centralized configuration for the RetailMart data pipeline.

Holds all file paths, database settings, and constants used across
the pipeline so that no module hardcodes a path. Edit this file if the
project is moved or the folder layout changes.
"""

from pathlib import Path

# ----------------------------------------------------------------------
# Base directory - resolved relative to this file so the pipeline works
# regardless of the current working directory it is launched from.
# ----------------------------------------------------------------------
BASE_DIR: Path = Path(__file__).resolve().parent.parent

# ----------------------------------------------------------------------
# Input data
# ----------------------------------------------------------------------
DATA_DIR: Path = BASE_DIR / "data"
SALES_CSV: Path = DATA_DIR / "sales_data.csv"
PRODUCTS_CSV: Path = DATA_DIR / "products.csv"
STORES_CSV: Path = DATA_DIR / "stores.csv"

# ----------------------------------------------------------------------
# Output artifacts
# ----------------------------------------------------------------------
OUTPUT_DIR: Path = BASE_DIR / "output"
CLEANED_SALES_CSV: Path = OUTPUT_DIR / "cleaned_sales.csv"
MERGED_DATA_CSV: Path = OUTPUT_DIR / "merged_data.csv"
CITY_REVENUE_CSV: Path = OUTPUT_DIR / "city_revenue.csv"
SUMMARY_REPORT_TXT: Path = OUTPUT_DIR / "summary_report.txt"
DATABASE_FILE: Path = OUTPUT_DIR / "retailmart.db"

# ----------------------------------------------------------------------
# Logs
# ----------------------------------------------------------------------
LOGS_DIR: Path = BASE_DIR / "logs"
LOG_FILE: Path = LOGS_DIR / "pipeline.log"

# ----------------------------------------------------------------------
# SQL files
# ----------------------------------------------------------------------
SQL_DIR: Path = BASE_DIR / "sql"
CREATE_TABLE_SQL: Path = SQL_DIR / "create_table.sql"
TOP_PRODUCTS_SQL: Path = SQL_DIR / "top_products.sql"
REVENUE_PER_STORE_SQL: Path = SQL_DIR / "revenue_per_store.sql"
MISSING_PRODUCTS_SQL: Path = SQL_DIR / "missing_products.sql"
MISSING_STORES_SQL: Path = SQL_DIR / "missing_stores.sql"
REVENUE_BY_CITY_SQL: Path = SQL_DIR / "revenue_by_city.sql"
DAILY_REVENUE_SQL: Path = SQL_DIR / "daily_revenue.sql"

# ----------------------------------------------------------------------
# Database
# ----------------------------------------------------------------------
DATABASE_URL: str = f"sqlite:///{DATABASE_FILE.as_posix()}"
RETAIL_SALES_TABLE: str = "retail_sales"

# ----------------------------------------------------------------------
# Validation constants
# ----------------------------------------------------------------------
VALID_STORE_IDS_SOURCE = STORES_CSV   # validated dynamically against this file
VALID_PRODUCT_IDS_SOURCE = PRODUCTS_CSV

# Date formats accepted from raw data before normalization
ACCEPTED_DATE_FORMATS = ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"]


def ensure_directories() -> None:
    """
    Ensure all output/log directories exist before the pipeline runs.

    This is called at the start of the pipeline so that ingestion,
    cleaning, and reporting steps can safely write files without
    each module repeating directory-creation logic.
    """
    for directory in (OUTPUT_DIR, LOGS_DIR, SQL_DIR, DATA_DIR):
        directory.mkdir(parents=True, exist_ok=True)
