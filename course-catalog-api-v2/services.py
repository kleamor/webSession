"""Shared application rules for REST and GraphQL."""
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from models import Course, Enrollment, Student

CONSTRAINT_ERRORS = {
    "students_email_key": ("EMAIL_TAKEN", "Student with this email already exists"),
    "enrollments_course_id_student_id_key": ("ALREADY_ENROLLED", "Student is already enrolled in this course"),
    "enrollments_course_id_fkey": ("COURSE_NOT_FOUND", "Course not found"),
    "enrollments_student_id_fkey": ("STUDENT_NOT_FOUND", "Student not found"),
    "courses_pkey": ("COURSE_ID_TAKEN", "Course id already exists"),
    "courses_id_key": ("COURSE_ID_TAKEN", "Course id already exists"),
}

class ServiceError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message

def commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        name = getattr(getattr(exc.orig, "diag", None), "constraint_name", None)
        known = CONSTRAINT_ERRORS.get(name)
        if known is None:
            raise
        raise ServiceError(*known) from exc

def create_student(db: Session, name: str, email: str) -> Student:
    student = Student(name=name, email=email)
    db.add(student)
    commit(db)
    db.refresh(student)
    return student

def create_course(db: Session, data: dict) -> Course:
    course = Course(**data)
    db.add(course)
    commit(db)
    db.refresh(course)
    return course

def update_course(db: Session, course_id: str, data: dict) -> Course:
    course = db.get(Course, course_id)
    if course is None:
        raise ServiceError("COURSE_NOT_FOUND", "Course not found")
    for key, value in data.items():
        setattr(course, key, value)
    commit(db)
    db.refresh(course)
    return course

def delete_course(db: Session, course_id: str) -> None:
    course = db.get(Course, course_id)
    if course is None:
        raise ServiceError("COURSE_NOT_FOUND", "Course not found")
    if db.scalar(select(Enrollment.id).where(Enrollment.course_id == course_id).limit(1)) is not None:
        raise ServiceError("COURSE_HAS_ENROLLMENTS", "Cancel enrollments before deleting this course")
    db.delete(course)
    commit(db)

def cancel_enrollment(db: Session, enrollment_id: int) -> None:
    enrollment = db.get(Enrollment, enrollment_id)
    if enrollment is None:
        raise ServiceError("ENROLLMENT_NOT_FOUND", "Enrollment not found")
    db.delete(enrollment)
    commit(db)

def enroll(db: Session, course_id: str, student_id: int) -> Enrollment:
    enrollment = Enrollment(course_id=course_id, student_id=student_id)
    db.add(enrollment)
    commit(db)
    db.refresh(enrollment)
    return enrollment

def like_course(db: Session, course_id: str) -> Course:
    course = db.scalars(update(Course).where(Course.id == course_id).values(likes=Course.likes + 1).returning(Course)).one_or_none()
    if course is None:
        db.rollback()
        raise ServiceError("COURSE_NOT_FOUND", "Course not found")
    commit(db)
    db.refresh(course)
    return course
