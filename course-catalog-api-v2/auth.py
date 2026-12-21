"""Login and access checks shared by REST and GraphQL."""
from collections import defaultdict, deque
from threading import Lock
from time import monotonic
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db import get_db
from models import Student, User
from schemas import RegisterIn, Token, UserOut
from security import DUMMY_HASH, create_access_token, password_hash, read_access_token
from services import ServiceError

SessionDep = Annotated[Session, Depends(get_db)]
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)
router = APIRouter(prefix="/auth", tags=["auth"])
LOGIN_WINDOW_SECONDS = 15 * 60
LOGIN_FAILURE_LIMIT = 5
_login_failures: dict[str, deque[float]] = defaultdict(deque)
_login_lock = Lock()


def _login_locked(ip: str) -> bool:
    now = monotonic()
    with _login_lock:
        attempts = _login_failures[ip]
        while attempts and now - attempts[0] >= LOGIN_WINDOW_SECONDS:
            attempts.popleft()
        return len(attempts) >= LOGIN_FAILURE_LIMIT


def _record_login_failure(ip: str) -> None:
    with _login_lock:
        _login_failures[ip].append(monotonic())


def _clear_login_failures(ip: str) -> None:
    with _login_lock:
        _login_failures.pop(ip, None)


def unauthorized(detail: str) -> HTTPException:
    return HTTPException(401, detail, headers={"WWW-Authenticate": "Bearer"})


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.email == email))
    hashed = user.password_hash if user else DUMMY_HASH
    valid, new_hash = password_hash.verify_and_update(password, hashed)
    if user and valid and new_hash:
        user.password_hash = new_hash
        db.commit()
    return user if user and valid else None


@router.post("/login", response_model=Token)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], request: Request, db: SessionDep):
    key = form.username.strip().lower()
    if _login_locked(key):
        raise HTTPException(429, "Too many login attempts", headers={"Retry-After": str(LOGIN_WINDOW_SECONDS)})
    user = authenticate(db, form.username.strip().lower(), form.password)
    if user is None:
        _record_login_failure(key)
        raise unauthorized("Incorrect email or password")
    _clear_login_failures(key)
    return Token(access_token=create_access_token(user.id, user.token_version))


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: RegisterIn, db: SessionDep):
    email = str(data.email).lower()
    if db.scalar(select(User.id).where(User.email == email)) is not None or db.scalar(select(Student.id).where(Student.email == email)) is not None:
        raise ServiceError("EMAIL_TAKEN", "Email already in use")
    student = Student(name=data.name, email=email)
    db.add(student)
    try:
        db.flush()
        user = User(email=email, password_hash=password_hash.hash(data.password), role="student", student_id=student.id)
        db.add(user)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ServiceError("EMAIL_TAKEN", "Email already in use") from exc
    db.refresh(user)
    return user


def get_optional_user(token: Annotated[str | None, Depends(oauth2_scheme)], db: SessionDep) -> User | None:
    if token is None:
        return None
    try:
        user_id, version = read_access_token(token)
    except jwt.InvalidTokenError:
        raise unauthorized("Invalid or expired token") from None
    user = db.get(User, user_id)
    if user is None or user.token_version != version:
        raise unauthorized("Invalid or expired token")
    return user


def get_current_user(user: Annotated[User | None, Depends(get_optional_user)]) -> User:
    if user is None:
        raise unauthorized("Not authenticated")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_admin(user: CurrentUser) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Admin role required")
    return user


AdminUser = Annotated[User, Depends(require_admin)]


def can_access_student(user: User, student_id: int) -> bool:
    return user.role == "admin" or user.student_id == student_id


@router.post("/logout-all", status_code=204)
def logout_all(user: CurrentUser, db: SessionDep):
    user.token_version += 1
    db.commit()
