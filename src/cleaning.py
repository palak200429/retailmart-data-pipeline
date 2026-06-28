"""
cleaning.py
===========
Task 2: Data Cleaning.

Handles duplicate removal, missing-value treatment, datatype
conversion, and invalid date handling for the raw sales DataFrame.
Each function is small and single-purpose so the pipeline stays easy
to read, test, and extend.
"""

import pandas as pd

from src.config import ACCEPTED_DATE_FORMATS
from src.logger import get_logger

logger = get_logger(__name__)


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate rows from a sales DataFrame.

    Args:
        df: Raw sales DataFrame.

    Returns:
        DataFrame with duplicate rows removed.
    """
    before = len(df)
    deduped = df.drop_duplicates()
    removed = before - len(deduped)

    if removed:
        logger.warning("Removed %d duplicate row(s) from sales data.", removed)
    else:
        logger.info("No duplicate rows found in sales data.")

    print(f"Duplicates found and removed: {removed}")
    return deduped


def fill_missing_quantity(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fill missing 'quantity' values with 0.

    Args:
        df: Sales DataFrame.

    Returns:
        DataFrame with missing quantity values filled.
    """
    missing_count = df["quantity"].isnull().sum()
    df = df.copy()
    df["quantity"] = df["quantity"].fillna(0)

    if missing_count:
        logger.warning("Filled %d missing 'quantity' value(s) with 0.", missing_count)
    else:
        logger.info("No missing 'quantity' values found.")

    return df


def drop_missing_amount(df: pd.DataFrame) -> pd.DataFrame:
    """
    Drop rows where 'amount' is NULL.

    Args:
        df: Sales DataFrame.

    Returns:
        DataFrame with NULL-amount rows removed.
    """
    before = len(df)
    cleaned = df.dropna(subset=["amount"])
    dropped = before - len(cleaned)

    if dropped:
        logger.warning("Dropped %d row(s) with NULL 'amount'.", dropped)
    else:
        logger.info("No rows with NULL 'amount' found.")

    print(f"Rows dropped due to missing amount: {dropped}")
    return cleaned


def convert_datatypes(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert 'quantity' to numeric, 'amount' to float, and 'sale_date' to datetime.

    Invalid/unparseable values become NaN / NaT rather than raising,
    so the pipeline never crashes on a single bad cell. Rows that end
    up with an unparseable quantity or date are logged as warnings.

    Args:
        df: Sales DataFrame after duplicate/null handling.

    Returns:
        DataFrame with corrected datatypes.
    """
    df = df.copy()

    # --- quantity: coerce non-numeric strings (e.g. 'abc') to NaN, then to 0 ---
    original_quantity = df["quantity"]
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    bad_quantity_mask = df["quantity"].isnull() & original_quantity.notnull()
    if bad_quantity_mask.any():
        logger.warning(
            "Found %d row(s) with non-numeric 'quantity' values; coerced to 0.",
            int(bad_quantity_mask.sum()),
        )
    df["quantity"] = df["quantity"].fillna(0).astype(int)

    # --- amount: coerce to float ---
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").astype(float)

    # --- sale_date: try each accepted format before giving up ---
    df["sale_date"] = df["sale_date"].apply(_parse_date)
    invalid_dates = df["sale_date"].isnull().sum()
    if invalid_dates:
        logger.warning("Found %d row(s) with invalid/unparseable 'sale_date' values.", invalid_dates)

    logger.info("Datatype conversion complete for quantity, amount, and sale_date.")
    return df


def _parse_date(value: object) -> pd.Timestamp:
    """
    Attempt to parse a single date value using the accepted formats.

    Args:
        value: Raw date value from the CSV (string or NaN).

    Returns:
        A pandas Timestamp if parsing succeeds, otherwise pd.NaT.
    """
    if pd.isnull(value):
        return pd.NaT

    text = str(value).strip()
    for fmt in ACCEPTED_DATE_FORMATS:
        try:
            return pd.to_datetime(text, format=fmt)
        except (ValueError, TypeError):
            continue

    # Last resort: let pandas try to infer it.
    parsed = pd.to_datetime(text, errors="coerce")
    return parsed


def handle_invalid_dates(df: pd.DataFrame, drop_invalid: bool = True) -> pd.DataFrame:
    """
    Handle rows where 'sale_date' could not be parsed (i.e. is NaT).

    Args:
        df: Sales DataFrame after convert_datatypes.
        drop_invalid: If True, drop rows with an unparseable date.
            If False, leave them as NaT for downstream handling.

    Returns:
        DataFrame with invalid-date rows resolved according to drop_invalid.
    """
    invalid_mask = df["sale_date"].isnull()
    invalid_count = int(invalid_mask.sum())

    if invalid_count == 0:
        logger.info("No invalid dates remaining.")
        return df

    if drop_invalid:
        logger.warning("Dropping %d row(s) with invalid 'sale_date'.", invalid_count)
        print(f"Rows dropped due to invalid date: {invalid_count}")
        return df[~invalid_mask].copy()

    logger.warning("%d row(s) retain an invalid 'sale_date' (NaT).", invalid_count)
    return df


def clean_sales_data(raw_sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Run the complete Task 2 cleaning sequence on raw sales data.

    Order of operations:
        1. Remove duplicates
        2. Fill missing quantity with 0
        3. Drop rows with NULL amount
        4. Convert datatypes (quantity, amount, sale_date)
        5. Drop rows with invalid/unparseable dates

    Args:
        raw_sales_df: The raw sales DataFrame straight from ingestion.

    Returns:
        A fully cleaned sales DataFrame.
    """
    logger.info("Starting sales data cleaning. Initial shape=%s", raw_sales_df.shape)

    df = remove_duplicates(raw_sales_df)
    df = fill_missing_quantity(df)
    df = drop_missing_amount(df)
    df = convert_datatypes(df)
    df = handle_invalid_dates(df, drop_invalid=True)

    logger.info("Sales data cleaning complete. Final shape=%s", df.shape)
    print(f"Cleaned sales data shape: {df.shape}")
    return df
