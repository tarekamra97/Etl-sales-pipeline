"""
ETL Pipeline - Sales Data
Author: Your Name
Description: Extracts raw sales CSV data, transforms and cleans it,
             and loads it into a SQLite data warehouse.
"""

import sqlite3
import csv
import os
import logging
from datetime import datetime

# ─── Logging Setup ────────────────────────────────────────────────────────────
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/etl.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ─── EXTRACT ──────────────────────────────────────────────────────────────────
def extract(filepath: str) -> list[dict]:
    """Read raw CSV data and return list of row dicts."""
    logger.info(f"Extracting data from: {filepath}")
    records = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(row)
    logger.info(f"Extracted {len(records)} records.")
    return records


# ─── TRANSFORM ────────────────────────────────────────────────────────────────
def transform(records: list[dict]) -> list[dict]:
    """
    Clean and enrich raw records:
      - Strip whitespace
      - Cast types (int, float)
      - Parse dates to ISO format
      - Calculate revenue = quantity * unit_price
      - Drop rows with missing critical fields
    """
    logger.info("Transforming data...")
    transformed = []
    skipped = 0

    for row in records:
        try:
            # Strip whitespace from all string fields
            row = {k: v.strip() for k, v in row.items()}

            # Skip rows with missing critical fields
            if not row.get("order_id") or not row.get("product") or not row.get("quantity") or not row.get("unit_price"):
                skipped += 1
                continue

            # Parse and standardize date
            raw_date = row["order_date"]
            try:
                parsed_date = datetime.strptime(raw_date, "%m/%d/%Y").strftime("%Y-%m-%d")
            except ValueError:
                parsed_date = raw_date  # Keep as-is if format is unexpected

            # Cast numeric types
            quantity = int(row["quantity"])
            unit_price = float(row["unit_price"])
            revenue = round(quantity * unit_price, 2)

            # Normalize region to uppercase
            region = row.get("region", "UNKNOWN").upper()

            transformed.append({
                "order_id":   row["order_id"],
                "order_date": parsed_date,
                "product":    row["product"].title(),
                "category":   row.get("category", "Uncategorized").title(),
                "region":     region,
                "quantity":   quantity,
                "unit_price": unit_price,
                "revenue":    revenue,
            })

        except (ValueError, KeyError) as e:
            logger.warning(f"Skipping malformed row {row}: {e}")
            skipped += 1

    logger.info(f"Transformed {len(transformed)} records. Skipped {skipped}.")
    return transformed


# ─── LOAD ─────────────────────────────────────────────────────────────────────
def load(records: list[dict], db_path: str):
    """Create schema and insert transformed records into SQLite."""
    logger.info(f"Loading data into: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create schema
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS dim_product (
            product_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT UNIQUE NOT NULL,
            category     TEXT
        );

        CREATE TABLE IF NOT EXISTS dim_region (
            region_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            region_name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS fact_sales (
            sale_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id   TEXT NOT NULL,
            order_date TEXT NOT NULL,
            product_id INTEGER REFERENCES dim_product(product_id),
            region_id  INTEGER REFERENCES dim_region(region_id),
            quantity   INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            revenue    REAL NOT NULL
        );
    """)

    inserted = 0
    for rec in records:
        # Upsert product dimension
        cursor.execute(
            "INSERT OR IGNORE INTO dim_product (product_name, category) VALUES (?, ?)",
            (rec["product"], rec["category"])
        )
        cursor.execute("SELECT product_id FROM dim_product WHERE product_name = ?", (rec["product"],))
        product_id = cursor.fetchone()[0]

        # Upsert region dimension
        cursor.execute(
            "INSERT OR IGNORE INTO dim_region (region_name) VALUES (?)",
            (rec["region"],)
        )
        cursor.execute("SELECT region_id FROM dim_region WHERE region_name = ?", (rec["region"],))
        region_id = cursor.fetchone()[0]

        # Insert fact
        cursor.execute("""
            INSERT INTO fact_sales (order_id, order_date, product_id, region_id, quantity, unit_price, revenue)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (rec["order_id"], rec["order_date"], product_id, region_id, rec["quantity"], rec["unit_price"], rec["revenue"]))
        inserted += 1

    conn.commit()
    conn.close()
    logger.info(f"Loaded {inserted} records into the database.")


# ─── PIPELINE RUNNER ──────────────────────────────────────────────────────────
def run_pipeline(input_file: str = "data/raw_sales.csv", db_file: str = "data/sales_warehouse.db"):
    logger.info("=" * 50)
    logger.info("ETL Pipeline Started")
    logger.info("=" * 50)

    raw_data    = extract(input_file)
    clean_data  = transform(raw_data)
    load(clean_data, db_file)

    logger.info("ETL Pipeline Completed Successfully.")


if __name__ == "__main__":
    run_pipeline()
