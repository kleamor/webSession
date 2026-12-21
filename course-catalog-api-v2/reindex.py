"""Fill missing or outdated course embeddings."""
from sqlalchemy import select

from ai import index_course
from db import SessionLocal
from models import Course

with SessionLocal() as db:
    for course_id in db.scalars(select(Course.id)).all():
        index_course(db, course_id)
