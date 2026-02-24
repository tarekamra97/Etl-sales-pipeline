"""
Unit Tests for ETL Pipeline
Run with: python -m pytest tests/
"""

import sys
import os
import sqlite3
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from etl_pipeline import extract, transform, load


# ─── Sample data ──────────────────────────────────────────────────────────────
SAMPLE_RECORDS = [
    {"order_id": "ORD-001", "order_date": "01/05/2024", "product": "wireless mouse",
     "category": "Electronics", "region": "north", "quantity": "3", "unit_price": "29.99"},
    {"order_id": "ORD-002", "order_date": "02/10/2024", "product": "office chair",
     "category": "Furniture", "region": "east", "quantity": "1", "unit_price": "249.99"},
    {"order_id": "ORD-003", "order_date": "bad-date", "product": "notebook",
     "category": "Stationery", "region": "west", "quantity": "5", "unit_price": "8.99"},
    # Missing product — should be skipped
    {"order_id": "ORD-004", "order_date": "03/01/2024", "product": "",
     "category": "Electronics", "region": "south", "quantity": "2", "unit_price": "19.99"},
]


# ─── Transform Tests ──────────────────────────────────────────────────────────
class TestTransform:
    def test_valid_records_returned(self):
        result = transform(SAMPLE_RECORDS)
        assert len(result) == 3  # ORD-004 should be skipped

    def test_revenue_calculated_correctly(self):
        result = transform(SAMPLE_RECORDS)
        order_1 = next(r for r in result if r["order_id"] == "ORD-001")
        assert order_1["revenue"] == round(3 * 29.99, 2)

    def test_date_normalized(self):
        result = transform(SAMPLE_RECORDS)
        order_1 = next(r for r in result if r["order_id"] == "ORD-001")
        assert order_1["order_date"] == "2024-01-05"

    def test_region_uppercased(self):
        result = transform(SAMPLE_RECORDS)
        for rec in result:
            assert rec["region"] == rec["region"].upper()

    def test_product_title_cased(self):
        result = transform(SAMPLE_RECORDS)
        order_1 = next(r for r in result if r["order_id"] == "ORD-001")
        assert order_1["product"] == "Wireless Mouse"

    def test_missing_product_skipped(self):
        result = transform(SAMPLE_RECORDS)
        order_ids = [r["order_id"] for r in result]
        assert "ORD-004" not in order_ids

    def test_quantity_is_int(self):
        result = transform(SAMPLE_RECORDS)
        for rec in result:
            assert isinstance(rec["quantity"], int)

    def test_unit_price_is_float(self):
        result = transform(SAMPLE_RECORDS)
        for rec in result:
            assert isinstance(rec["unit_price"], float)


# ─── Load Tests ───────────────────────────────────────────────────────────────
class TestLoad:
    def test_records_inserted(self, tmp_path):
        db_path = str(tmp_path / "test.db")
        clean = transform(SAMPLE_RECORDS)
        load(clean, db_path)
        conn = sqlite3.connect(db_path)
        count = conn.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0]
        conn.close()
        assert count == len(clean)

    def test_dimension_tables_populated(self, tmp_path):
        db_path = str(tmp_path / "test.db")
        clean = transform(SAMPLE_RECORDS)
        load(clean, db_path)
        conn = sqlite3.connect(db_path)
        products = conn.execute("SELECT COUNT(*) FROM dim_product").fetchone()[0]
        regions  = conn.execute("SELECT COUNT(*) FROM dim_region").fetchone()[0]
        conn.close()
        assert products > 0
        assert regions > 0

    def test_duplicate_dimensions_not_inserted(self, tmp_path):
        db_path = str(tmp_path / "test.db")
        clean = transform(SAMPLE_RECORDS * 3)  # Run same records 3 times
        load(clean, db_path)
        conn = sqlite3.connect(db_path)
        products = conn.execute("SELECT COUNT(*) FROM dim_product").fetchone()[0]
        conn.close()
        assert products == 3  # Should still only have 3 unique products


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
