"""
test_pipeline.py
=================
Pytest test suite for the RetailMart data pipeline.

Covers ingestion validation, cleaning logic (duplicates, missing
values, datatype conversion), transformation (merge + revenue calc),
and a full end-to-end run of run_pipeline() against the real sample
data shipped in /data.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.cleaning import (
    clean_sales_data,
    convert_datatypes,
    drop_missing_amount,
    fill_missing_quantity,
    remove_duplicates,
)
from src.config import PRODUCTS_CSV, SALES_CSV, STORES_CSV
from src.ingestion import load_csv
from src.pipeline import run_pipeline
from src.transformation import calculate_total_revenue, merge_datasets, revenue_by_city
from src.utils import EmptyDataError, FileNotFoundInPipelineError
from src.validation import validate_foreign_keys


# ----------------------------------------------------------------------
# Fixtures
# ----------------------------------------------------------------------
@pytest.fixture
def raw_sales_df() -> pd.DataFrame:
    """A small synthetic raw sales DataFrame with known data issues."""
    return pd.DataFrame(
        {
            "sale_id": ["S1", "S2", "S2", "S3", "S4"],
            "store_id": ["ST01", "ST02", "ST02", "ST01", "ST03"],
            "product_id": ["P101", "P102", "P102", "P999", "P101"],
            "quantity": [2, None, None, 3, "abc"],
            "sale_date": ["2024-01-01", "2024-01-02", "2024-01-02", "bad_date", "2024-01-03"],
            "amount": [100.0, None, None, 50.0, 75.0],
        }
    )


# ----------------------------------------------------------------------
# Ingestion tests
# ----------------------------------------------------------------------
def test_load_csv_missing_file_raises() -> None:
    """Loading a nonexistent file should raise FileNotFoundInPipelineError, not crash."""
    with pytest.raises(FileNotFoundInPipelineError):
        load_csv(Path("does_not_exist.csv"), ["a", "b"], "fake.csv")


def test_load_real_sales_csv_succeeds() -> None:
    """The shipped sales_data.csv should load successfully with all required columns."""
    df = load_csv(
        SALES_CSV,
        ["sale_id", "store_id", "product_id", "quantity", "sale_date", "amount"],
        "sales_data.csv",
    )
    assert not df.empty
    assert "sale_id" in df.columns


# ----------------------------------------------------------------------
# Cleaning tests
# ----------------------------------------------------------------------
def test_remove_duplicates_drops_exact_dupes(raw_sales_df: pd.DataFrame) -> None:
    result = remove_duplicates(raw_sales_df)
    assert len(result) == 4  # one exact duplicate row removed


def test_fill_missing_quantity_replaces_nan_with_zero(raw_sales_df: pd.DataFrame) -> None:
    result = fill_missing_quantity(raw_sales_df)
    assert result["quantity"].isnull().sum() == 0


def test_drop_missing_amount_removes_null_rows(raw_sales_df: pd.DataFrame) -> None:
    result = drop_missing_amount(raw_sales_df)
    assert result["amount"].isnull().sum() == 0
    assert len(result) == 3  # two rows had NULL amount


def test_convert_datatypes_handles_bad_quantity_and_date(raw_sales_df: pd.DataFrame) -> None:
    cleaned = drop_missing_amount(fill_missing_quantity(raw_sales_df))
    result = convert_datatypes(cleaned)
    assert pd.api.types.is_integer_dtype(result["quantity"])
    assert pd.api.types.is_float_dtype(result["amount"])
    # 'bad_date' should become NaT, not raise
    assert result["sale_date"].isnull().sum() >= 1


def test_clean_sales_data_end_to_end_no_nulls_in_quantity_or_amount(raw_sales_df: pd.DataFrame) -> None:
    result = clean_sales_data(raw_sales_df)
    assert result["quantity"].isnull().sum() == 0
    assert result["amount"].isnull().sum() == 0
    assert result["sale_date"].isnull().sum() == 0  # invalid dates dropped


# ----------------------------------------------------------------------
# Validation tests
# ----------------------------------------------------------------------
def test_validate_foreign_keys_flags_invalid_product(raw_sales_df: pd.DataFrame) -> None:
    products_df = pd.DataFrame({"product_id": ["P101", "P102"]})
    stores_df = pd.DataFrame({"store_id": ["ST01", "ST02", "ST03"]})

    valid_df, invalid_df = validate_foreign_keys(raw_sales_df, products_df, stores_df)
    assert "P999" in invalid_df["product_id"].values
    assert "P999" not in valid_df["product_id"].values


# ----------------------------------------------------------------------
# Transformation tests
# ----------------------------------------------------------------------
def test_merge_and_total_revenue_calculation() -> None:
    sales_df = pd.DataFrame(
        {
            "sale_id": ["S1"],
            "store_id": ["ST01"],
            "product_id": ["P101"],
            "quantity": [3],
            "sale_date": [pd.Timestamp("2024-01-01")],
            "amount": [300.0],
        }
    )
    products_df = pd.DataFrame(
        {"product_id": ["P101"], "product_name": ["Widget"], "category": ["Test"], "price": [100.0]}
    )
    stores_df = pd.DataFrame(
        {"store_id": ["ST01"], "store_name": ["Test Store"], "city": ["Mumbai"], "region": ["West"]}
    )

    merged = merge_datasets(sales_df, products_df, stores_df)
    merged = calculate_total_revenue(merged)

    assert merged.loc[0, "total_revenue"] == 300.0  # 3 * 100.0


def test_revenue_by_city_sorted_descending() -> None:
    df = pd.DataFrame(
        {"city": ["Mumbai", "Delhi", "Mumbai"], "total_revenue": [100.0, 500.0, 200.0]}
    )
    result = revenue_by_city(df)
    assert result.iloc[0]["city"] == "Delhi"
    assert result.iloc[0]["total_revenue"] == 500.0


# ----------------------------------------------------------------------
# End-to-end pipeline test
# ----------------------------------------------------------------------
def test_run_pipeline_end_to_end_succeeds() -> None:
    """The full pipeline should run against real sample data without crashing."""
    assert SALES_CSV.exists()
    assert PRODUCTS_CSV.exists()
    assert STORES_CSV.exists()

    result = run_pipeline()
    assert result is True
