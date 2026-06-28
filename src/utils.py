"""
utils.py
========
Shared utilities, custom exceptions, and small helper functions used
across the pipeline. Keeping these in one place avoids duplicated
code in ingestion, cleaning, and validation modules.
"""

from pathlib import Path
from typing import Union

import pandas as pd


class PipelineError(Exception):
    """Base exception for all custom pipeline errors."""


class FileNotFoundInPipelineError(PipelineError):
    """Raised when an expected input file does not exist on disk."""


class EmptyDataError(PipelineError):
    """Raised when a CSV file is found but contains no rows."""


class InvalidColumnsError(PipelineError):
    """Raised when a DataFrame is missing one or more required columns."""


class DatabaseOperationError(PipelineError):
    """Raised when a database read/write operation fails."""


def validate_file_exists(file_path: Union[str, Path]) -> Path:
    """
    Confirm that a file exists on disk before attempting to read it.

    Args:
        file_path: Path to the file to check.

    Returns:
        The validated Path object.

    Raises:
        FileNotFoundInPipelineError: If the file does not exist.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundInPipelineError(f"Required file not found: {path}")
    return path


def validate_dataframe_not_empty(df: pd.DataFrame, source_name: str) -> None:
    """
    Confirm a DataFrame has at least one row.

    Args:
        df: DataFrame to check.
        source_name: Human-readable name of the source, used in the
            error message (e.g. 'sales_data.csv').

    Raises:
        EmptyDataError: If the DataFrame has zero rows.
    """
    if df.empty:
        raise EmptyDataError(f"Source '{source_name}' loaded but contains 0 rows.")


def validate_required_columns(
    df: pd.DataFrame, required_columns: list[str], source_name: str
) -> None:
    """
    Confirm a DataFrame contains every column the pipeline expects.

    Args:
        df: DataFrame to check.
        required_columns: List of column names that must be present.
        source_name: Human-readable name of the source, used in errors.

    Raises:
        InvalidColumnsError: If any required column is missing.
    """
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise InvalidColumnsError(
            f"Source '{source_name}' is missing required columns: {missing}"
        )


def format_currency(value: float) -> str:
    """Format a numeric value as an Indian Rupee currency string."""
    try:
        return f"\u20b9{value:,.2f}"
    except (ValueError, TypeError):
        return "N/A"


def safe_divide(numerator: float, denominator: float) -> float:
    """Divide two numbers, returning 0.0 instead of raising on a zero denominator."""
    return numerator / denominator if denominator else 0.0
