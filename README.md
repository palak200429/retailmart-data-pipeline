# RetailMart Data Pipeline

A production-style ETL pipeline that ingests, cleans, validates, transforms,
and loads RetailMart's daily retail sales data, then generates business
reports and SQL-driven insights.

Built for the "Junior Data Engineer" technical assignment, but structured the
way a real internal data pipeline at a retail company would be: modular
source code, centralized config and logging, custom exceptions, parametrized
SQL files, and a pytest test suite.

---

## Project Overview

RetailMart Pvt. Ltd. runs a chain of retail stores across India. Every day,
three raw CSV files land from upstream systems:

- **`sales_data.csv`** — daily sales transactions (messy: duplicates, missing
  values, bad types, invalid dates, invalid store/product references)
- **`products.csv`** — product master data (name, category, price)
- **`stores.csv`** — store master data (name, city, region)

This pipeline turns that raw, messy input into:

- A cleaned, validated sales dataset
- A merged analytical dataset with `total_revenue` per transaction
- City/region/product/store-level revenue rollups
- A queryable SQLite database (`retail_sales`, `products`, `stores` tables)
- A set of reusable SQL reports (top products, revenue per store/day, missing
  data, revenue by city, daily revenue)
- A plain-text executive summary report

All of it runs from a single command: `python main.py`.

---

## Folder Structure

```text
RetailMart-Data-Pipeline/
│
├── data/                       # Raw input CSVs (sample data, intentionally messy)
│   ├── sales_data.csv
│   ├── products.csv
│   └── stores.csv
│
├── output/                     # Generated on each run
│   ├── cleaned_sales.csv
│   ├── merged_data.csv
│   ├── city_revenue.csv
│   ├── summary_report.txt
│   └── retailmart.db
│
├── logs/
│   └── pipeline.log            # Timestamped INFO/WARNING/ERROR log of every run
│
├── sql/
│   ├── create_table.sql
│   ├── top_products.sql
│   ├── revenue_per_store.sql
│   ├── missing_products.sql
│   ├── missing_stores.sql
│   ├── revenue_by_city.sql
│   └── daily_revenue.sql
│
├── src/
│   ├── config.py                # All paths & constants, centralized
│   ├── logger.py                # Shared logging setup (file + console)
│   ├── ingestion.py              # Task 1: load CSVs, shapes, missing-value reports
│   ├── cleaning.py               # Task 2: dedupe, fill/drop nulls, fix types/dates
│   ├── validation.py             # Foreign-key style validation (store/product IDs)
│   ├── transformation.py         # Task 3: merge, total_revenue, aggregations
│   ├── database.py               # Task 4: SQLite load via SQLAlchemy, run SQL files
│   ├── reporting.py              # Task 5: summary_report.txt generation
│   ├── utils.py                  # Custom exceptions & shared helpers
│   └── pipeline.py               # Task 6: run_pipeline() orchestrator + error handling
│
├── tests/
│   └── test_pipeline.py          # pytest suite covering every stage
│
├── requirements.txt
├── pytest.ini
├── README.md
└── main.py                       # Entry point: python main.py
```

---

## Installation

Requires Python 3.11+.

```bash
# 1. Unzip and enter the project
cd RetailMart-Data-Pipeline

# 2. (Recommended) create a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## How to Run

```bash
python main.py
```

That single command runs the full pipeline: ingestion → cleaning →
validation → transformation → SQLite load → SQL reports → summary report.
No manual steps or file edits are required — the sample data in `data/` is
already in place.

To run the test suite:

```bash
pytest
```

To re-run on your own data, just replace the three CSVs in `data/` with
files that follow the same column schema (see [Sample Data](#sample-data)
below), then run `python main.py` again.

---

## Expected Output

Console output streams through six stages (ingestion, cleaning, validation,
transformation, database load, SQL reports, summary report), printing shapes,
missing-value summaries, cleaning stats, and aggregation tables as it goes.

After a successful run, you'll have:

| File | Description |
|---|---|
| `output/cleaned_sales.csv` | Sales data after dedup, null handling, type fixes |
| `output/merged_data.csv` | Final merged sales+products+stores with `total_revenue` |
| `output/city_revenue.csv` | Total revenue per city, sorted descending |
| `output/summary_report.txt` | Executive summary: totals, top product/store/city |
| `output/retailmart.db` | SQLite database with `retail_sales`, `products`, `stores` tables |
| `logs/pipeline.log` | Full timestamped log of the run (INFO/WARNING/ERROR) |

Example `summary_report.txt`:

```text
==================================================
RetailMart Data Pipeline - Summary Report
==================================================

Total Transactions   : 13
Total Revenue        : ₹7,327.00
Average Revenue      : ₹563.62
Maximum Revenue      : ₹1,950.00
Minimum Revenue      : ₹0.00

Top Selling Product  : Britannia Biscuits Family Pack
Top Selling Store    : RetailMart Andheri
Top Selling City     : Mumbai

==================================================
```

> Numbers above will vary slightly depending on the exact sample data
> shipped with the project, since the raw data includes randomized-looking
> messy rows by design.

### Screenshots

*(Add screenshots of your terminal output and `summary_report.txt` here
before submitting, if your evaluator expects visuals.)*

```text
[ screenshot placeholder: terminal output of `python main.py` ]
[ screenshot placeholder: contents of output/summary_report.txt ]
[ screenshot placeholder: output/retailmart.db opened in a SQLite viewer ]
```

---

## Sample Data

`data/sales_data.csv` ships with intentional, realistic data-quality issues
so the cleaning logic has something real to do:

- Exact duplicate rows (same `sale_id`, repeated)
- Missing `quantity` values
- Missing `amount` values
- A non-numeric `quantity` (`"abc"`)
- An alternate date format (`07-01-2024` instead of `2024-01-07`)
- A completely unparseable date (`not_a_date`)
- An invalid `product_id` not present in `products.csv` (`P999`)
- An invalid `store_id` not present in `stores.csv` (`ST11`)

`products.csv` has 15 products across Grocery, Personal Care, Household,
Dairy, Snacks, and Beverages categories. `stores.csv` has 10 stores across
8 Indian cities and 4 regions (North/South/East/West).

---

## SQL Queries

All queries live in `sql/` as standalone `.sql` files and are executed
automatically by the pipeline against the `retail_sales` / `products` /
`stores` tables once they're loaded into SQLite. You can also open
`output/retailmart.db` in any SQLite browser and run them manually.

| File | Purpose |
|---|---|
| `create_table.sql` | Reference DDL for the `retail_sales` table |
| `top_products.sql` | Top 3 best-selling products by quantity sold |
| `revenue_per_store.sql` | Total revenue per store, per day |
| `missing_products.sql` | Products with zero recorded sales |
| `missing_stores.sql` | Stores with zero recorded sales |
| `revenue_by_city.sql` | Total revenue per city, descending |
| `daily_revenue.sql` | Total revenue across all stores, per day |

---

## Project Features

**Data Ingestion**
- Loads all 3 CSVs into pandas DataFrames with schema validation
- Prints shape and first 5 rows of each source
- Generates a missing-value report per column

**Data Cleaning**
- Removes exact duplicate rows (reports how many were found)
- Fills missing `quantity` with `0`
- Drops rows with a NULL `amount`
- Coerces `quantity`/`amount` to numeric, `sale_date` to datetime
  (multiple accepted date formats), without ever crashing on bad cells
- Drops rows where `sale_date` still can't be parsed after coercion

**Data Validation**
- Cross-checks every `store_id` / `product_id` in sales against the
  store/product master files
- Separates and reports invalid rows instead of silently dropping them

**Data Transformation**
- Merges sales + products + stores into one analytical DataFrame
- Computes `total_revenue = quantity × price`
- NumPy-based revenue statistics (mean/max/min)
- Revenue by city, revenue by region
- Top-selling products (by quantity), top-selling stores (by revenue)

**SQLite Loading**
- Creates `output/retailmart.db` automatically via SQLAlchemy
- Loads the merged dataset into `retail_sales`, plus `products` and
  `stores` master tables (needed for the missing-data queries)
- Runs every `.sql` file in `sql/` and prints the results

**Reporting**
- Generates `output/summary_report.txt`: total transactions, total/average/
  max/min revenue, top product, top store, top city

**Logging**
- Every ETL step is logged to `logs/pipeline.log` *and* the console
- Timestamps on every line; INFO for normal steps, WARNING for data-quality
  issues (duplicates, missing values, invalid dates/IDs), ERROR for failures

**Error Handling**
- Custom exception hierarchy (`FileNotFoundInPipelineError`,
  `EmptyDataError`, `InvalidColumnsError`, `DatabaseOperationError`)
- Missing files, empty CSVs, bad columns, bad datatypes, and database
  failures are all caught, logged, and reported with a clear message —
  the pipeline never crashes with a raw traceback
- A final catch-all in `run_pipeline()` guarantees graceful failure even
  for unexpected exceptions

**Code Quality**
- PEP8-formatted, fully type-hinted, docstrings on every public function
- Small, single-purpose functions; no duplicated cleaning/validation logic
- Centralized config (`config.py`) — no hardcoded paths scattered around

**Testing**
- `tests/test_pipeline.py` covers ingestion errors, every cleaning step,
  foreign-key validation, merge/revenue calculations, and a full
  end-to-end `run_pipeline()` run against the real sample data

---

## Future Improvements

- Swap SQLite for a real warehouse (Postgres/BigQuery) behind the same
  `database.py` interface
- Add data-quality thresholds that fail the pipeline (or alert) if, say,
  more than X% of rows are invalid, instead of always proceeding
- Parametrize date-range / incremental loads instead of always doing a
  full reload
- Add a `dbt`-style data quality test layer on top of `retail_sales`
- Containerize with Docker and add a scheduler (Airflow/Prefect) for
  daily automated runs
- Add CI (GitHub Actions) to run `pytest` on every push

---

## Tech Stack

- Python 3.11+
- pandas, NumPy
- SQLAlchemy + SQLite
- Python `logging` module
- pytest
