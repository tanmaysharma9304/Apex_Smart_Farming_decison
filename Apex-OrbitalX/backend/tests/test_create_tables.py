"""
Tests for create_tables.py. Uses a temporary schema inside a transaction that
is rolled back, so the real tables are never touched.

Run from backend/:  python -B tests/test_create_tables.py
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text
from sqlalchemy.orm import Session

from create_tables import create_missing_tables
from database import engine
from models import Farmer


class CreateTablesTest(unittest.TestCase):
    def setUp(self):
        self.connection = engine.connect()
        self.transaction = self.connection.begin()
        self.connection.execute(text("CREATE SCHEMA create_tables_test"))
        self.connection.execute(text("SET LOCAL search_path TO create_tables_test"))

    def tearDown(self):
        self.transaction.rollback()
        self.connection.close()

    def test_empty_database_gets_a_working_farmers_table(self):
        self.assertEqual(create_missing_tables(self.connection), ["farmers"])
        with Session(bind=self.connection) as db:
            farmer = Farmer(full_name="Test", phone="9000000000", password_hash="x")
            db.add(farmer)
            db.flush()
            db.refresh(farmer)
            self.assertIsNotNone(farmer.farmer_id)
            self.assertEqual(farmer.taluk, "Sindhanur")
            self.assertIsNotNone(farmer.created_at)

    def test_second_run_keeps_existing_rows(self):
        create_missing_tables(self.connection)
        self.connection.execute(text(
            "INSERT INTO farmers (full_name, phone, password_hash) VALUES ('Test', '9000000000', 'x')"
        ))
        self.assertEqual(create_missing_tables(self.connection), [])
        count = self.connection.execute(text("SELECT count(*) FROM farmers")).scalar()
        self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
