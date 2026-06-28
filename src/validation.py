"""
validation.py
==============
Validation logic for foreign-key style integrity checks: ensuring
every store_id and product_id referenced in sales_data actually
exists in stores.csv / products.csv. Invalid references are isolated
and removed from the cleaning pipeline, and reported back so the
business team knows what was dropped and why.
"""

from typing import Tuple

import pandas as pd

from src.logger import get_logger

logger = get_logger(__name__)


def validate_foreign_keys(
    sales_df: pd.DataFrame, products_df: pd.DataFrame, stores_df: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Split sales records into valid and invalid based on referential integrity.

    A sales row is considered invalid if its store_id is not present in
    stores_df, or its product_id is not present in products_df.

    Args:
        sales_df: Sales transactions DataFrame.
        products_df: Product master DataFrame.
        stores_df: Store master DataFrame.

    Returns:
        A tuple of (valid_sales_df, invalid_sales_df).
    """
    valid_store_ids = set(stores_df["store_id"].astype(str))
    valid_product_ids = set(products_df["product_id"].astype(str))

    store_mask = sales_df["store_id"].astype(str).isin(valid_store_ids)
    product_mask = sales_df["product_id"].astype(str).isin(valid_product_ids)

    valid_mask = store_mask & product_mask
    valid_df = sales_df[valid_mask].copy()
    invalid_df = sales_df[~valid_mask].copy()

    if not invalid_df.empty:
        bad_stores = invalid_df.loc[~store_mask, "store_id"].unique().tolist()
        bad_products = invalid_df.loc[~product_mask, "product_id"].unique().tolist()
        logger.warning(
            "Found %d sales row(s) with invalid references. Bad store_ids=%s, Bad product_ids=%s",
            len(invalid_df),
            bad_stores,
            bad_products,
        )
    else:
        logger.info("All sales rows reference valid store_id and product_id values.")

    logger.info("Validation complete: %d valid rows, %d invalid rows.", len(valid_df), len(invalid_df))
    return valid_df, invalid_df


def report_invalid_records(invalid_df: pd.DataFrame) -> None:
    """
    Print a readable summary of sales rows dropped for referential integrity reasons.

    Args:
        invalid_df: DataFrame of rows that failed validate_foreign_keys.
    """
    if invalid_df.empty:
        print("\nNo invalid store_id / product_id references found.")
        return

    print(f"\n{len(invalid_df)} sales row(s) dropped due to invalid store_id or product_id:")
    print(invalid_df[["sale_id", "store_id", "product_id"]].to_string(index=False))
