"""Load the demo catalog after migrations, only when the database is empty."""
from pathlib import Path

from sqlalchemy import func, select

from db import engine
from models import Course

with engine.begin() as connection:
    if connection.scalar(select(func.count()).select_from(Course)) == 0:
        sql = Path(__file__).with_name("seed.sql").read_text(encoding="utf-8")
        connection.exec_driver_sql(sql, execution_options={"no_parameters": True})
        print("demo catalog loaded")
