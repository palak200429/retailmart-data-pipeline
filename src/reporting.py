"""
reporting.py
============
Task 5: Reporting & Insights.

Builds the final text summary report (Total Transactions, Total
Revenue, Average/Max/Min Revenue, Top Selling Product/Store/City)
and writes it to output/summary_report.txt.
"""

from pathlib import Path

import pandas as pd

from src.logger import get_logger
from src.utils import format_currency

logger = get_logger(__name__)


def build_summary_report(merged_df: pd.DataFrame) -> str:
    """
    Build the summary report text from the final merged DataFrame.

    Args:
        merged_df: Final merged DataFrame including 'total_revenue'.

    Returns:
        The full report content as a string.
    """
    total_transactions = len(merged_df)
    total_revenue = merged_df["total_revenue"].sum()
    avg_revenue = merged_df["total_revenue"].mean()
    max_revenue = merged_df["total_revenue"].max()
    min_revenue = merged_df["total_revenue"].min()

    top_product_row = (
        merged_df.groupby("product_name")["quantity"].sum().sort_values(ascending=False).head(1)
    )
    top_product = top_product_row.index[0] if not top_product_row.empty else "N/A"

    top_store_row = (
        merged_df.groupby("store_name")["total_revenue"].sum().sort_values(ascending=False).head(1)
    )
    top_store = top_store_row.index[0] if not top_store_row.empty else "N/A"

    top_city_row = (
        merged_df.groupby("city")["total_revenue"].sum().sort_values(ascending=False).head(1)
    )
    top_city = top_city_row.index[0] if not top_city_row.empty else "N/A"

    report_lines = [
        "=" * 50,
        "RetailMart Data Pipeline - Summary Report",
        "=" * 50,
        "",
        f"Total Transactions   : {total_transactions}",
        f"Total Revenue        : {format_currency(total_revenue)}",
        f"Average Revenue      : {format_currency(avg_revenue)}",
        f"Maximum Revenue      : {format_currency(max_revenue)}",
        f"Minimum Revenue      : {format_currency(min_revenue)}",
        "",
        f"Top Selling Product  : {top_product}",
        f"Top Selling Store    : {top_store}",
        f"Top Selling City     : {top_city}",
        "",
        "=" * 50,
    ]

    report_text = "\n".join(report_lines)
    logger.info("Summary report generated successfully.")
    return report_text


def write_summary_report(report_text: str, output_path: Path) -> None:
    """
    Write the summary report text to disk.

    Args:
        report_text: The full report content.
        output_path: Destination path (output/summary_report.txt).
    """
    try:
        output_path.write_text(report_text, encoding="utf-8")
        logger.info("Summary report written to %s", output_path)
        print(f"\n{report_text}")
        print(f"\nSummary report saved to: {output_path}")
    except OSError as exc:
        logger.error("Failed to write summary report to %s: %s", output_path, exc)
        print(f"ERROR: Could not write summary report - {exc}")
