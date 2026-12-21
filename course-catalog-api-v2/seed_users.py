"""Create four demo accounts after the catalog seed has been loaded."""
from sqlalchemy import select

from db import SessionLocal
from models import Student, User
from security import password_hash

USERS = [
    ("admin@example.com", "admin", None, "admin-demo-password"),
    ("aigerim@example.com", "student", 1, "aigerim-demo-pass"),
    ("daniyar@example.com", "student", 2, "daniyar-demo-pass"),
    ("asel@example.com", "student", 3, "asel-demo-password"),
]


def seed() -> None:
    with SessionLocal.begin() as db:
        student_ids = set(db.scalars(select(Student.id)).all())
        missing = {student_id for _, _, student_id, _ in USERS if student_id is not None} - student_ids
        if missing:
            raise RuntimeError(f"Missing student IDs {sorted(missing)}. Load seed.sql on a fresh DB first.")
        created = 0
        for email, role, student_id, password in USERS:
            exists = db.scalar(select(User.id).where(User.email == email))
            if exists is None:
                db.add(User(email=email, role=role, student_id=student_id, password_hash=password_hash.hash(password)))
                created += 1
    print(f"created demo users: {created}")


if __name__ == "__main__":
    seed()
