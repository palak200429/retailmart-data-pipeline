"""
database.py
===========
Task 4: Data Loading (SQL).

Creates the SQLite database, loads the final merged DataFrame into a
'retail_sales' table via SQLAlchemy, and provides a helper to execute
arbitrary SQL query files against that table.
"""

from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

from src.config import CREATE_TABLE_SQL, DATABASE_URL, RETAIL_SALES_TABLE
from src.logger import get_logger
from src.utils import DatabaseOperationError

logger = get_logger(__name__)


def get_engine() -> Engine:
    """
    Create (or connect to) the SQLite database engine.

    Returns:
        A SQLAlchemy Engine pointed at output/retailmart.db.

    Raises:
        DatabaseOperationError: If the engine cannot be created.
    """
    try:
        engine = create_engine(DATABASE_URL)
        logger.info("Database engine created -> %s", DATABASE_URL)
        return engine
    except SQLAlchemyError as exc:
        raise DatabaseOperationError(f"Failed to create database engine: {exc}") from exc


def run_create_table_script(engine: Engine, sql_path: Path = CREATE_TABLE_SQL) -> None:
    """
    Execute the create_table.sql script to (re)create the retail_sales table.

    Args:
        engine: SQLAlchemy engine connected to the target database.
        sql_path: Path to the create_table.sql script.

    Raises:
        DatabaseOperationError: If the script cannot be executed.
    """
    try:
        script = sql_path.read_text(encoding="utf-8")
        with engine.begin() as connection:
            for statement in script.split(";"):
                statement = statement.strip()
                if statement:
                    connection.execute(text(statement))
        logger.info("Executed create_table.sql successfully.")
    except (SQLAlchemyError, OSError) as exc:
        raise DatabaseOperationError(f"Failed to run create_table.sql: {exc}") from exc


def load_to_database(df: pd.DataFrame, engine: Engine, table_name: str = RETAIL_SALES_TABLE) -> None:
    """
    Load a DataFrame into a SQLite table, replacing any existing table.

    Args:
        df: The final merged DataFrame to persist.
        engine: SQLAlchemy engine connected to the target database.
        table_name: Name of the destination table.

    Raises:
        DatabaseOperationError: If the write operation fails.
    """
    try:
        # Convert datetime column to ISO strings for clean SQLite storage.
        df_to_save = df.copy()
        if "sale_date" in df_to_save.columns:
            df_to_save["sale_date"] = df_to_save["sale_date"].dt.strftime("%Y-%m-%d")

        df_to_save.to_sql(table_name, con=engine, if_exists="replace", index=False)
        logger.info("Loaded %d rows into table '%s'.", len(df_to_save), table_name)
        print(f"\nLoaded {len(df_to_save)} rows into SQLite table '{table_name}'.")
    except SQLAlchemyError as exc:
        raise DatabaseOperationError(f"Failed to load data into '{table_name}': {exc}") from exc


def load_master_tables(products_df: pd.DataFrame, stores_df: pd.DataFrame, engine: Engine) -> None:
    """
    Load the products and stores master DataFrames into their own tables.

    These tables are required by SQL files such as missing_products.sql
    and missing_stores.sql, which compare the master lists against
    retail_sales to find products/stores with no recorded activity.

    Args:
        products_df: Product master DataFrame.
        stores_df: Store master DataFrame.
        engine: SQLAlchemy engine connected to the target database.

    Raises:
        DatabaseOperationError: If either write operation fails.
    """
    try:
        products_df.to_sql("products", con=engine, if_exists="replace", index=False)
        stores_df.to_sql("stores", con=engine, if_exists="replace", index=False)
        logger.info("Loaded 'products' (%d rows) and 'stores' (%d rows) master tables.",
                    len(products_df), len(stores_df))
    except SQLAlchemyError as exc:
        raise DatabaseOperationError(f"Failed to load master tables: {exc}") from exc


def run_sql_file(engine: Engine, sql_path: Path) -> pd.DataFrame:
    """
    Execute a .sql query file and return the result as a DataFrame.

    Args:
        engine: SQLAlchemy engine connected to the target database.
        sql_path: Path to a .sql file containing a single SELECT query.

    Returns:
        Query results as a DataFrame.

    Raises:
        DatabaseOperationError: If the file cannot be read or executed.
    """
    try:
        query = sql_path.read_text(encoding="utf-8")
        with engine.connect() as connection:
            result_df = pd.read_sql(text(query), connection)
        logger.info("Executed SQL file '%s' -> %d row(s) returned.", sql_path.name, len(result_df))
        return result_df
    except (SQLAlchemyError, OSError) as exc:
        raise DatabaseOperationError(f"Failed to execute SQL file '{sql_path}': {exc}") from exc
