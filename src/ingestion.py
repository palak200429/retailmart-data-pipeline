"""
ingestion.py
============
Task 1: Data Ingestion.

Responsible for loading the three raw CSV sources (sales, products,
stores) into pandas DataFrames, reporting their shapes and first rows,
and summarizing missing values - all with proper error handling for
missing files, empty files, and bad columns.
"""

from pathlib import Path
from typing import Dict

import pandas as pd

from src.logger import get_logger
from src.utils import (
    EmptyDataError,
    FileNotFoundInPipelineError,
    InvalidColumnsError,
    validate_dataframe_not_empty,
    validate_file_exists,
    validate_required_columns,
)

logger = get_logger(__name__)

# Expected schema for each raw source - used to fail fast on bad input.
SALES_REQUIRED_COLUMNS = ["sale_id", "store_id", "product_id", "quantity", "sale_date", "amount"]
PRODUCTS_REQUIRED_COLUMNS = ["product_id", "product_name", "category", "price"]
STORES_REQUIRED_COLUMNS = ["store_id", "store_name", "city", "region"]


def load_csv(file_path: Path, required_columns: list[str], source_name: str) -> pd.DataFrame:
    """
    Load a single CSV file into a DataFrame with full validation.

    Args:
        file_path: Path to the CSV file on disk.
        required_columns: Columns the CSV must contain.
        source_name: Human-readable name for logging/error messages.

    Returns:
        The loaded DataFrame.

    Raises:
        FileNotFoundInPipelineError: If the file does not exist.
        EmptyDataError: If the file has no rows.
        InvalidColumnsError: If required columns are missing.
    """
    logger.info("Loading source '%s' from %s", source_name, file_path)
    validate_file_exists(file_path)

    try:
        df = pd.read_csv(file_path)
    except pd.errors.EmptyDataError as exc:
        raise EmptyDataError(f"Source '{source_name}' is an empty CSV file.") from exc
    except pd.errors.ParserError as exc:
        raise InvalidColumnsError(f"Source '{source_name}' could not be parsed: {exc}") from exc

    validate_dataframe_not_empty(df, source_name)
    validate_required_columns(df, required_columns, source_name)

    logger.info("Loaded '%s' successfully -> shape=%s", source_name, df.shape)
    return df


def load_all_sources(sales_path: Path, products_path: Path, stores_path: Path) -> Dict[str, pd.DataFrame]:
    """
    Load sales, products, and stores CSVs into a dictionary of DataFrames.

    Args:
        sales_path: Path to sales_data.csv.
        products_path: Path to products.csv.
        stores_path: Path to stores.csv.

    Returns:
        Dict with keys 'sales', 'products', 'stores' mapping to DataFrames.
    """
    sales_df = load_csv(sales_path, SALES_REQUIRED_COLUMNS, "sales_data.csv")
    products_df = load_csv(products_path, PRODUCTS_REQUIRED_COLUMNS, "products.csv")
    stores_df = load_csv(stores_path, STORES_REQUIRED_COLUMNS, "stores.csv")

    return {"sales": sales_df, "products": products_df, "stores": stores_df}


def print_overview(df: pd.DataFrame, name: str) -> None:
    """
    Print and log the shape and first five rows of a DataFrame.

    Args:
        df: DataFrame to summarize.
        name: Human-readable name for display (e.g. 'sales_data').
    """
    logger.info("--- %s overview ---", name)
    logger.info("%s shape: %s", name, df.shape)
    print(f"\n{name} shape: {df.shape}")
    print(f"{name} first 5 rows:")
    print(df.head(5).to_string(index=False))


def report_missing_values(df: pd.DataFrame, name: str) -> pd.Series:
    """
    Print, log, and return a summary of missing values per column.

    Args:
        df: DataFrame to inspect.
        name: Human-readable name for display.

    Returns:
        A Series mapping column name -> count of missing values,
        limited to columns that actually have at least one null.
    """
    missing_counts = df.isnull().sum()
    missing_counts = missing_counts[missing_counts > 0]

    print(f"\nMissing value report for {name}:")
    if missing_counts.empty:
        print("  No missing values found.")
        logger.info("%s: no missing values found.", name)
    else:
        print(missing_counts.to_string())
        for col, count in missing_counts.items():
            logger.warning("%s: column '%s' has %d missing value(s).", name, col, count)

    return missing_counts
