-- create_table.sql
-- Creates the retail_sales table that holds the final merged dataset.
-- Note: the pipeline itself loads data via pandas.to_sql(if_exists="replace"),
-- which already creates the table from the DataFrame schema. This script is
-- provided for reference / manual setup and for environments where the table
-- needs to be created independently of the Python pipeline.

DROP TABLE IF EXISTS retail_sales;

CREATE TABLE retail_sales (
    sale_id        TEXT,
    store_id       TEXT,
    product_id     TEXT,
    quantity       INTEGER,
    sale_date      TEXT,
    amount         REAL,
    product_name   TEXT,
    category       TEXT,
    price          REAL,
    store_name     TEXT,
    city           TEXT,
    region          TEXT,
    total_revenue  REAL
);
