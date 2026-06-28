"""
main.py
=======
Entry point for the RetailMart Data Pipeline.

Run with:
    python main.py

This simply calls run_pipeline(), which executes every ETL stage
(ingestion -> cleaning -> validation -> transformation -> database
load -> reporting) and handles all errors internally so this script
never needs its own try/except.
"""

import sys

from src.pipeline import run_pipeline


def main() -> None:
    """Run the pipeline and exit with an appropriate status code."""
    success = run_pipeline()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
