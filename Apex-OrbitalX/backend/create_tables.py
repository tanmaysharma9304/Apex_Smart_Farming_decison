"""
Create the database tables that do not exist yet.

Run before the server starts on a new database (for example on Render):
    python create_tables.py

Safe to run again: an existing table and its rows are never changed.
"""

from sqlalchemy import inspect

import models  # noqa: F401  (registers the tables on Base)
from database import Base, engine


def create_missing_tables(bind) -> list[str]:
    """Create missing tables and return their names."""
    existing = set(inspect(bind).get_table_names())
    missing = [name for name in Base.metadata.tables if name not in existing]
    Base.metadata.create_all(bind=bind)
    return missing


if __name__ == "__main__":
    with engine.begin() as connection:
        created = create_missing_tables(connection)
    print("Tables created:", ", ".join(created) if created else "none, all exist already")
