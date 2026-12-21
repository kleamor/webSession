import json
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Response, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from db import get_db
import ai
import auth
from auth import AdminUser, CurrentUser, can_access_student
from counter import sql_query_header
from config import settings
from graphql_api import graphql_app
import problem
import services
import realtime
from models import Course, Enrollment, Student
from schemas import CourseIn, CourseOut, CourseStats, CourseUpdate, EnrollmentDetail, EnrollmentIn, EnrollmentOut, StudentIn, StudentOut, UserOut

app = FastAPI(title="Course Catalog API")
app.middleware("http")(sql_query_header)
problem.install(app)
app.include_router(auth.router)
app.include_router(ai.router)
app.include_router(graphql_app, prefix="/graphql")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin], allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"], allow_headers=["Authorization", "Content-Type"], allow_credentials=False, expose_headers=["X-Total-Count"])


@app.get("/")
def read_root():
    return {"message": "Course Catalog API is running"}


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(503, "Database unavailable") from None
    return {"status": "ok"}


@app.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user


@app.get("/courses", response_model=list[CourseOut])
def list_courses(response: Response, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), level: Literal["beginner", "intermediate", "advanced"] | None = None, is_elective: bool | None = None, sort: Literal["title", "popular"] = "popular", db: Session = Depends(get_db)):
    stmt = select(Course)
    if is_elective is not None:
        stmt = stmt.where(Course.is_elective == is_elective)
    if level is not None:
        stmt = stmt.where(Course.level == level)
    response.headers["X-Total-Count"] = str(db.scalar(select(func.count()).select_from(stmt.subquery())))
    order_by = (Course.title, Course.id) if sort == "title" else (Course.likes.desc(), Course.id)
    return list(db.scalars(stmt.order_by(*order_by).limit(page_size).offset((page - 1) * page_size)))


@app.get("/courses/{course_id}", response_model=CourseOut)
def get_course(course_id: str, db: Session = Depends(get_db)):
    course = db.get(Course, course_id)
    if course is None:
        raise services.ServiceError("COURSE_NOT_FOUND", "Course not found")
    return course


@app.post("/courses", response_model=CourseOut, status_code=201)
def create_course(data: CourseIn, _: AdminUser, db: Session = Depends(get_db)):
    course = services.create_course(db, data.model_dump())
    ai.index_course(db, course.id)
    db.refresh(course)
    return course


@app.put("/courses/{course_id}", response_model=CourseOut)
async def update_course(course_id: str, data: CourseUpdate, _: AdminUser, db: Session = Depends(get_db)):
    course = services.update_course(db, course_id, data.model_dump())
    ai.index_course(db, course_id)
    db.refresh(course)
    await realtime.broadcast({"type": "course.updated", "courseId": course_id})
    return course


@app.delete("/courses/{course_id}", status_code=204)
async def delete_course(course_id: str, _: AdminUser, db: Session = Depends(get_db)):
    services.delete_course(db, course_id)
    await realtime.broadcast({"type": "course.deleted", "courseId": course_id})
    return Response(status_code=204)


@app.post("/courses/{course_id}/like", response_model=CourseOut)
async def like_course(course_id: str, _: CurrentUser, db: Session = Depends(get_db)):
    course = services.like_course(db, course_id)
    await realtime.publish(db, "course.liked", course_id)
    return course


@app.post("/students", response_model=StudentOut, status_code=201)
def create_student(data: StudentIn, _: AdminUser, db: Session = Depends(get_db)):
    return services.create_student(db, data.name, data.email)


@app.post("/enrollments", response_model=EnrollmentOut, status_code=201)
async def create_enrollment(data: EnrollmentIn, user: CurrentUser, db: Session = Depends(get_db)):
    if not can_access_student(user, data.student_id):
        raise HTTPException(403, "You can enroll only yourself")
    enrollment = services.enroll(db, data.course_id, data.student_id)
    await realtime.publish(db, "enrollment.created", data.course_id)
    return enrollment


@app.delete("/enrollments/{enrollment_id}", status_code=204)
async def delete_enrollment(enrollment_id: int, user: CurrentUser, db: Session = Depends(get_db)):
    enrollment = db.get(Enrollment, enrollment_id)
    if enrollment is None:
        raise services.ServiceError("ENROLLMENT_NOT_FOUND", "Enrollment not found")
    if not can_access_student(user, enrollment.student_id):
        raise services.ServiceError("ENROLLMENT_NOT_FOUND", "Enrollment not found")
    course_id = enrollment.course_id
    services.cancel_enrollment(db, enrollment_id)
    await realtime.publish(db, "enrollment.deleted", course_id)
    return Response(status_code=204)


@app.get("/enrollments", response_model=list[EnrollmentDetail])
def list_enrollments(_: AdminUser, db: Session = Depends(get_db)):
    stmt = select(Enrollment.id, Enrollment.course_id, Enrollment.student_id, Enrollment.enrolled_at, Course.title.label("course_title"), Student.name.label("student_name")).join(Enrollment.course).join(Enrollment.student).order_by(Enrollment.id)
    return [dict(row) for row in db.execute(stmt).mappings()]


@app.get("/students", response_model=list[StudentOut])
def list_students(_: AdminUser, db: Session = Depends(get_db)):
    return list(db.scalars(select(Student).order_by(Student.id)))


@app.get("/students/{student_id}", response_model=StudentOut)
def get_student(student_id: int, user: CurrentUser, db: Session = Depends(get_db)):
    student = db.get(Student, student_id)
    if student is None:
        raise services.ServiceError("STUDENT_NOT_FOUND", "Student not found")
    if not can_access_student(user, student_id):
        raise HTTPException(404, "Student not found")
    return student


@app.get("/students/{student_id}/enrollments", response_model=list[EnrollmentDetail])
def student_enrollments(student_id: int, user: CurrentUser, db: Session = Depends(get_db)):
    student = db.get(Student, student_id)
    if student is None:
        raise services.ServiceError("STUDENT_NOT_FOUND", "Student not found")
    if not can_access_student(user, student_id):
        raise HTTPException(404, "Student not found")
    stmt = select(Enrollment.id, Enrollment.course_id, Enrollment.student_id, Enrollment.enrolled_at, Course.title.label("course_title"), Student.name.label("student_name")).join(Enrollment.course).join(Enrollment.student).where(Enrollment.student_id == student_id).order_by(Enrollment.id)
    return [dict(row) for row in db.execute(stmt).mappings()]


@app.get("/stats/courses", response_model=list[CourseStats])
def course_stats(db: Session = Depends(get_db)):
    stmt = select(Course.id.label("course_id"), func.count(Enrollment.id).label("enrolled")).outerjoin(Course.enrollments).group_by(Course.id).order_by(Course.id)
    return [dict(row) for row in db.execute(stmt).mappings()]


@app.post("/ws/ticket")
def create_ws_ticket(user: CurrentUser):
    return {"ticket": realtime.issue_ticket(user.id), "expiresIn": realtime.TICKET_TTL_SECONDS}


@app.websocket("/ws")
async def course_updates(websocket: WebSocket):
    origin = websocket.headers.get("origin")
    user_id = realtime.consume_ticket(websocket.query_params.get("ticket"))
    if origin != settings.frontend_origin or user_id is None:
        await websocket.close(code=4401 if user_id is None else 4403)
        return
    await websocket.accept()
    if not realtime.add(websocket, user_id):
        await websocket.close(code=4429)
        return
    try:
        while True:
            message = await websocket.receive()
            if message["type"] == "websocket.disconnect":
                break
            data = message.get("text")
            try:
                valid = data is not None and len(data.encode()) <= 1024 and json.loads(data) == {"type": "ping"}
            except ValueError:
                valid = False
            if not valid:
                await websocket.close(code=1008)
                break
            await websocket.send_json({"type": "pong"})
    finally:
        realtime.remove(websocket)
