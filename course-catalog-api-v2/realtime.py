"""Single-process WebSocket tickets and course counter broadcasting."""
from secrets import token_urlsafe
from threading import Lock
from time import monotonic

from fastapi import WebSocket
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models import Course, Enrollment

TICKET_TTL_SECONDS = 30
_tickets: dict[str, tuple[int, float]] = {}
_ticket_lock = Lock()
_clients: dict[WebSocket, int] = {}


def issue_ticket(user_id: int) -> str:
    ticket = token_urlsafe(32)
    now = monotonic()
    with _ticket_lock:
        for expired in [key for key, (_, expiry) in _tickets.items() if expiry < now]:
            _tickets.pop(expired, None)
        _tickets[ticket] = (user_id, now + TICKET_TTL_SECONDS)
    return ticket


def consume_ticket(ticket: str | None) -> int | None:
    if not ticket:
        return None
    with _ticket_lock:
        value = _tickets.pop(ticket, None)
    if value is None or value[1] < monotonic():
        return None
    return value[0]


def course_stats(db: Session, course_id: str) -> dict | None:
    stmt = (
        select(Course.id, Course.likes, func.count(Enrollment.id).label("enrolled"))
        .outerjoin(Enrollment, Enrollment.course_id == Course.id)
        .where(Course.id == course_id)
        .group_by(Course.id, Course.likes)
    )
    row = db.execute(stmt).mappings().one_or_none()
    return dict(row) if row is not None else None


def add(websocket: WebSocket, user_id: int) -> bool:
    if list(_clients.values()).count(user_id) >= 5:
        return False
    _clients[websocket] = user_id
    return True


def remove(websocket: WebSocket) -> None:
    _clients.pop(websocket, None)


async def broadcast(message: dict) -> None:
    for websocket in tuple(_clients):
        try:
            await websocket.send_json(message)
        except Exception:
            remove(websocket)


async def publish(db: Session, event: str, course_id: str) -> None:
    stats = course_stats(db, course_id)
    if stats is None:
        return
    field = "likes" if event == "course.liked" else "enrolled"
    await broadcast({"type": event, "courseId": course_id, field: stats[field]})
