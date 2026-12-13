"""Generate database/schema.sql (PostgreSQL DDL) straight from the SQLAlchemy models,
so the SQL file can never drift from the code.

Run from the backend folder:  python -m scripts.generate_schema
"""
from pathlib import Path

from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateIndex, CreateTable

from app.db.base import Base
import app.models  # noqa: F401

out = ["-- AUTO-GENERATED from backend/app/models. Do not edit by hand.\n"
       "-- Apply with: psql $DATABASE_URL -f database/schema.sql\n"]
dialect = postgresql.dialect()
for table in Base.metadata.sorted_tables:
    out.append(str(CreateTable(table).compile(dialect=dialect)).strip() + ";\n")
    for index in sorted(table.indexes, key=lambda i: i.name):
        out.append(str(CreateIndex(index).compile(dialect=dialect)).strip() + ";\n")

target = Path(__file__).resolve().parents[2] / "database" / "schema.sql"
target.write_text("\n".join(out))
print(f"Wrote {target} ({len(Base.metadata.tables)} tables)")
