# 🔄 ETL Sales Pipeline

A production-style ETL (Extract, Transform, Load) pipeline built with **Python** and **SQL** that processes raw sales data into a structured data warehouse for analytics.

---

## 📐 Architecture

```
raw_sales.csv
      │
      ▼
 [EXTRACT]  → Read CSV, validate structure
      │
      ▼
 [TRANSFORM] → Clean types, normalize fields, calculate revenue
      │
      ▼
  [LOAD]    → Populate star schema in SQLite (fact + dimension tables)
      │
      ▼
 analytics.sql → Run business intelligence queries
```

---

## 📁 Project Structure

```
etl-sales-pipeline/
├── src/
│   └── etl_pipeline.py       # Core ETL logic (Extract, Transform, Load)
├── sql/
│   └── analytics.sql         # Business analytics SQL queries
├── data/
│   └── raw_sales.csv         # Sample raw input data
├── tests/
│   └── test_etl.py           # Unit tests (pytest)
├── logs/                     # Auto-generated run logs
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🗃️ Data Warehouse Schema (Star Schema)

```
          dim_product                dim_region
         ┌─────────────┐            ┌─────────────┐
         │ product_id  │            │ region_id   │
         │ product_name│            │ region_name │
         │ category    │            └──────┬──────┘
         └──────┬──────┘                   │
                │                          │
                └──────────┬───────────────┘
                           │
                      fact_sales
                ┌──────────────────────┐
                │ sale_id              │
                │ order_id             │
                │ order_date           │
                │ product_id (FK)      │
                │ region_id  (FK)      │
                │ quantity             │
                │ unit_price           │
                │ revenue              │
                └──────────────────────┘
```

---

## ⚙️ Features

- **Extract** – Reads structured CSV files into memory
- **Transform** – Cleans & validates data:
  - Strips whitespace, title-cases strings
  - Parses and normalizes dates to ISO-8601 (`YYYY-MM-DD`)
  - Casts numeric types (int/float)
  - Calculates derived `revenue` field (`quantity × unit_price`)
  - Skips and logs malformed/incomplete rows
- **Load** – Writes to a **SQLite star schema** with:
  - `fact_sales` for transactional data
  - `dim_product` and `dim_region` dimension tables
  - Upsert logic to prevent duplicate dimension entries
- **Logging** – Full run logs saved to `logs/etl.log`
- **Analytics** – 5 pre-built SQL queries for business insights

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+

### Installation

```bash
git clone https://github.com/your-username/etl-sales-pipeline.git
cd etl-sales-pipeline
pip install -r requirements.txt
```

### Run the Pipeline

```bash
python src/etl_pipeline.py
```

**Expected output:**
```
[INFO] ETL Pipeline Started
[INFO] Extracted 25 records.
[INFO] Transformed 24 records. Skipped 1.
[INFO] Loaded 24 records into the database.
[INFO] ETL Pipeline Completed Successfully.
```

### Run Tests

```bash
python -m pytest tests/ -v
```

---

## 📊 Sample Analytics Queries

After running the pipeline, open `data/sales_warehouse.db` in any SQLite client and run the queries in `sql/analytics.sql`.

**Example — Top Products by Revenue:**

| Product            | Category    | Units Sold | Total Revenue |
|--------------------|-------------|------------|---------------|
| Office Chair       | Furniture   | 6          | $1,499.94     |
| Standing Desk      | Furniture   | 2          | $799.98       |
| Mechanical Keyboard| Electronics | 4          | $359.96       |
| Wireless Mouse     | Electronics | 15         | $449.85       |

---

## 🛠️ Tech Stack

| Tool       | Purpose                      |
|------------|------------------------------|
| Python     | ETL orchestration & logic    |
| SQLite     | Lightweight data warehouse   |
| SQL        | Analytics & reporting        |
| pytest     | Unit testing                 |
| csv module | File I/O (stdlib)            |
| logging    | Observability                |

---

## 📈 Future Improvements

- [ ] Add PostgreSQL support via `psycopg2`
- [ ] Schedule pipeline with Apache Airflow
- [ ] Add a data quality report (row counts, null checks, min/max)
- [ ] Load to cloud (AWS S3 / BigQuery)
- [ ] Add a Jupyter notebook with visualizations

---

## 📄 License

MIT License
