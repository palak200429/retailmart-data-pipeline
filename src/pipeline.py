"""
pipeline.py
===========
Task 6: Pipeline & Error Handling.

Defines run_pipeline(), the single entry point that runs every ETL
stage in order: ingestion -> cleaning -> validation -> transformation
-> database load -> reporting. Every stage is wrapped in error
handling so a missing file, empty CSV, or database failure is logged
and reported with a clear message instead of crashing the program.
"""

import pandas as pd

from src.cleaning import clean_sales_data
from src.config import (
    CITY_REVENUE_CSV,
    CLEANED_SALES_CSV,
    CREATE_TABLE_SQL,
    DAILY_REVENUE_SQL,
    MERGED_DATA_CSV,
    MISSING_PRODUCTS_SQL,
    MISSING_STORES_SQL,
    PRODUCTS_CSV,
    REVENUE_BY_CITY_SQL,
    REVENUE_PER_STORE_SQL,
    SALES_CSV,
    STORES_CSV,
    SUMMARY_REPORT_TXT,
    TOP_PRODUCTS_SQL,
    ensure_directories,
)
from src.database import (
    get_engine,
    load_master_tables,
    load_to_database,
    run_create_table_script,
    run_sql_file,
)
from src.ingestion import load_all_sources, print_overview, report_missing_values
from src.logger import get_logger
from src.reporting import build_summary_report, write_summary_report
from src.transformation import (
    revenue_by_city,
    top_selling_products,
    top_selling_stores,
    transform,
)
from src.utils import (
    DatabaseOperationError,
    EmptyDataError,
    FileNotFoundInPipelineError,
    InvalidColumnsError,
    PipelineError,
)
from src.validation import report_invalid_records, validate_foreign_keys

logger = get_logger(__name__)


def run_pipeline() -> bool:
    """
    Run the complete RetailMart ETL pipeline end to end.

    Stages:
        1. Ingestion   - load sales, products, stores CSVs
        2. Cleaning    - dedupe, fill/drop nulls, fix datatypes/dates
        3. Validation  - drop rows with invalid store_id/product_id
        4. Transform   - merge data, compute total_revenue, aggregates
        5. Database    - create table, load merged data into SQLite
        6. Reporting   - write summary_report.txt

    Every stage is wrapped in error handling. If a file is missing,
    empty, malformed, or a database operation fails, the pipeline logs
    the error, prints a meaningful message, and exits gracefully
    instead of crashing.

    Returns:
        True if the pipeline completed successfully, False otherwise.
    """
    logger.info("=" * 60)
    logger.info("PIPELINE STARTED")
    logger.info("=" * 60)

    try:
        ensure_directories()

        # ---------------- Stage 1: Ingestion ----------------
        print("\n" + "=" * 50)
        print("STAGE 1: DATA INGESTION")
        print("=" * 50)
        sources = load_all_sources(SALES_CSV, PRODUCTS_CSV, STORES_CSV)
        sales_df, products_df, stores_df = sources["sales"], sources["products"], sources["stores"]

        print_overview(sales_df, "sales_data")
        print_overview(products_df, "products")
        print_overview(stores_df, "stores")

        report_missing_values(sales_df, "sales_data")
        report_missing_values(products_df, "products")
        report_missing_values(stores_df, "stores")

        # ---------------- Stage 2: Cleaning ----------------
        print("\n" + "=" * 50)
        print("STAGE 2: DATA CLEANING")
        print("=" * 50)
        cleaned_sales_df = clean_sales_data(sales_df)
        cleaned_sales_df.to_csv(CLEANED_SALES_CSV, index=False)
        logger.info("Saved cleaned sales data to %s", CLEANED_SALES_CSV)

        # ---------------- Stage 3: Validation ----------------
        print("\n" + "=" * 50)
        print("STAGE 3: DATA VALIDATION (Store/Product IDs)")
        print("=" * 50)
        valid_sales_df, invalid_sales_df = validate_foreign_keys(
            cleaned_sales_df, products_df, stores_df
        )
        report_invalid_records(invalid_sales_df)

        # ---------------- Stage 4: Transformation ----------------
        print("\n" + "=" * 50)
        print("STAGE 4: DATA TRANSFORMATION")
        print("=" * 50)
        merged_df = transform(valid_sales_df, products_df, stores_df)
        merged_df.to_csv(MERGED_DATA_CSV, index=False)
        logger.info("Saved merged data to %s", MERGED_DATA_CSV)

        city_revenue_df = revenue_by_city(merged_df)
        city_revenue_df.to_csv(CITY_REVENUE_CSV, index=False)
        logger.info("Saved city revenue breakdown to %s", CITY_REVENUE_CSV)
        print("\nRevenue by city (descending):")
        print(city_revenue_df.to_string(index=False))

        print("\nTop 3 selling products:")
        print(top_selling_products(merged_df, top_n=3).to_string(index=False))

        print("\nTop 3 selling stores:")
        print(top_selling_stores(merged_df, top_n=3).to_string(index=False))

        # ---------------- Stage 5: Database Load ----------------
        print("\n" + "=" * 50)
        print("STAGE 5: LOAD TO SQLITE DATABASE")
        print("=" * 50)
        engine = get_engine()
        run_create_table_script(engine, CREATE_TABLE_SQL)
        load_to_database(merged_df, engine)
        load_master_tables(products_df, stores_df, engine)

        # ---------------- Stage 5b: Run SQL Query Files ----------------
        print("\n" + "=" * 50)
        print("STAGE 5b: RUNNING SQL QUERY FILES")
        print("=" * 50)
        sql_queries = {
            "Top 3 selling products": TOP_PRODUCTS_SQL,
            "Revenue per store per day": REVENUE_PER_STORE_SQL,
            "Products with no recorded sales": MISSING_PRODUCTS_SQL,
            "Stores with no recorded sales": MISSING_STORES_SQL,
            "Revenue by city": REVENUE_BY_CITY_SQL,
            "Daily revenue (all stores)": DAILY_REVENUE_SQL,
        }
        for description, sql_path in sql_queries.items():
            print(f"\n-- {description} ({sql_path.name}) --")
            result_df = run_sql_file(engine, sql_path)
            print(result_df.to_string(index=False) if not result_df.empty else "(no rows)")

        # ---------------- Stage 6: Reporting ----------------
        print("\n" + "=" * 50)
        print("STAGE 6: SUMMARY REPORT")
        print("=" * 50)
        report_text = build_summary_report(merged_df)
        write_summary_report(report_text, SUMMARY_REPORT_TXT)

        logger.info("PIPELINE COMPLETED SUCCESSFULLY")
        print("\nPipeline completed successfully.")
        return True

    except FileNotFoundInPipelineError as exc:
        logger.error("Missing file error: %s", exc)
        print(f"\nERROR: A required file was not found.\nDetails: {exc}")
        return False

    except EmptyDataError as exc:
        logger.error("Empty data error: %s", exc)
        print(f"\nERROR: One of the input files is empty.\nDetails: {exc}")
        return False

    except InvalidColumnsError as exc:
        logger.error("Invalid columns error: %s", exc)
        print(f"\nERROR: Input file has invalid/missing columns.\nDetails: {exc}")
        return False

    except DatabaseOperationError as exc:
        logger.error("Database error: %s", exc)
        print(f"\nERROR: A database operation failed.\nDetails: {exc}")
        return False

    except PipelineError as exc:
        logger.error("Pipeline error: %s", exc)
        print(f"\nERROR: The pipeline encountered an issue.\nDetails: {exc}")
        return False

    except Exception as exc:  # noqa: BLE001 - final safety net, never crash
        logger.exception("Unexpected error during pipeline execution: %s", exc)
        print(f"\nUNEXPECTED ERROR: {exc}\nCheck logs/pipeline.log for full details.")
        return False
