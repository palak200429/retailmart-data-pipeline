"""
transformation.py
==================
Task 3: Data Transformation.

Merges sales, products, and stores into one analytical DataFrame,
computes total_revenue, and produces summary aggregations: revenue
statistics, revenue by city, revenue by region, top products, and
top stores.
"""

from typing import Dict

import numpy as np
import pandas as pd

from src.logger import get_logger

logger = get_logger(__name__)


def merge_datasets(
    sales_df: pd.DataFrame, products_df: pd.DataFrame, stores_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Merge cleaned sales data with product and store master data.

    Args:
        sales_df: Cleaned, validated sales DataFrame.
        products_df: Product master DataFrame.
        stores_df: Store master DataFrame.

    Returns:
        A single merged DataFrame joined on product_id and store_id.
    """
    merged = sales_df.merge(products_df, on="product_id", how="inner")
    merged = merged.merge(stores_df, on="store_id", how="inner")

    logger.info("Merged sales+products+stores -> shape=%s", merged.shape)
    print(f"\nMerged dataset shape: {merged.shape}")
    print(merged.head(5).to_string(index=False))
    return merged


def calculate_total_revenue(merged_df: pd.DataFrame) -> pd.DataFrame:
    """
    Add a 'total_revenue' column computed as quantity * price.

    Args:
        merged_df: Merged sales/products/stores DataFrame.

    Returns:
        DataFrame with an added 'total_revenue' column.
    """
    df = merged_df.copy()
    df["total_revenue"] = df["quantity"].astype(float) * df["price"].astype(float)
    logger.info("Calculated 'total_revenue' for %d rows.", len(df))
    return df


def revenue_statistics(df: pd.DataFrame) -> Dict[str, float]:
    """
    Compute mean, max, and min of total_revenue using NumPy.

    Args:
        df: DataFrame containing a 'total_revenue' column.

    Returns:
        Dict with keys 'mean', 'max', 'min'.
    """
    revenue_array = df["total_revenue"].to_numpy()
    stats = {
        "mean": float(np.mean(revenue_array)),
        "max": float(np.max(revenue_array)),
        "min": float(np.min(revenue_array)),
    }

    logger.info(
        "Revenue statistics -> mean=%.2f, max=%.2f, min=%.2f",
        stats["mean"], stats["max"], stats["min"],
    )
    print(f"\nRevenue statistics: mean={stats['mean']:.2f}, max={stats['max']:.2f}, min={stats['min']:.2f}")
    return stats


def revenue_by_city(df: pd.DataFrame) -> pd.DataFrame:
    """
    Group total_revenue by city, sorted descending.

    Args:
        df: Merged DataFrame with 'city' and 'total_revenue' columns.

    Returns:
        DataFrame with columns ['city', 'total_revenue'], sorted descending.
    """
    result = (
        df.groupby("city")["total_revenue"]
        .sum()
        .reset_index()
        .sort_values(by="total_revenue", ascending=False)
        .reset_index(drop=True)
    )
    logger.info("Computed revenue by city for %d cities.", len(result))
    return result


def revenue_by_region(df: pd.DataFrame) -> pd.DataFrame:
    """
    Group total_revenue by region, sorted descending.

    Args:
        df: Merged DataFrame with 'region' and 'total_revenue' columns.

    Returns:
        DataFrame with columns ['region', 'total_revenue'], sorted descending.
    """
    result = (
        df.groupby("region")["total_revenue"]
        .sum()
        .reset_index()
        .sort_values(by="total_revenue", ascending=False)
        .reset_index(drop=True)
    )
    logger.info("Computed revenue by region for %d regions.", len(result))
    return result


def top_selling_products(df: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    """
    Find the top-N best-selling products by total quantity sold.

    Args:
        df: Merged DataFrame with 'product_name' and 'quantity' columns.
        top_n: Number of top products to return.

    Returns:
        DataFrame with columns ['product_name', 'quantity'], sorted descending.
    """
    result = (
        df.groupby("product_name")["quantity"]
        .sum()
        .reset_index()
        .sort_values(by="quantity", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )
    logger.info("Computed top %d selling products.", top_n)
    return result


def top_selling_stores(df: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    """
    Find the top-N best-selling stores by total revenue.

    Args:
        df: Merged DataFrame with 'store_name' and 'total_revenue' columns.
        top_n: Number of top stores to return.

    Returns:
        DataFrame with columns ['store_name', 'total_revenue'], sorted descending.
    """
    result = (
        df.groupby("store_name")["total_revenue"]
        .sum()
        .reset_index()
        .sort_values(by="total_revenue", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )
    logger.info("Computed top %d selling stores.", top_n)
    return result


def transform(sales_df: pd.DataFrame, products_df: pd.DataFrame, stores_df: pd.DataFrame) -> pd.DataFrame:
    """
    Run the full Task 3 transformation sequence.

    Args:
        sales_df: Cleaned, validated sales DataFrame.
        products_df: Product master DataFrame.
        stores_df: Store master DataFrame.

    Returns:
        The final merged DataFrame including 'total_revenue'.
    """
    merged = merge_datasets(sales_df, products_df, stores_df)
    merged = calculate_total_revenue(merged)
    revenue_statistics(merged)
    return merged
