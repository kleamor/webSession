"""Search, recommendations and catalog answers; AI_MODE=mock needs no network."""
import hashlib
import json
import logging
import math
import re
from collections import defaultdict, deque
from pathlib import Path
from time import monotonic

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select

from auth import CurrentUser, SessionDep
from config import settings
from models import Course, CourseEmbedding, Enrollment
from services import ServiceError

log = logging.getLogger("uvicorn.error")
NO_COURSES = "В каталоге нет подходящих курсов"
STOP = {"a", "an", "and", "the", "in", "of", "to", "with", "for", "i", "is", "about", "how", "want", "learn", "course", "courses"}
calls: dict[int, deque] = defaultdict(deque)


def words(text):
    return [w for w in re.findall(r"\w+", text.lower()) if w not in STOP]


def model_name():
    return settings.openai_embedding_model if settings.ai_mode == "live" else "mock-bow"


def openai_call(method, **kwargs):
    if not settings.openai_api_key:
        raise ServiceError("AI_UNAVAILABLE", "AI is not configured")
    from openai import OpenAI, OpenAIError
    client = OpenAI(api_key=settings.openai_api_key, timeout=20, max_retries=1)
    start = monotonic()
    try:
        result = (client.embeddings.create if method == "embed" else client.chat.completions.create)(**kwargs)
    except OpenAIError:
        raise ServiceError("AI_UNAVAILABLE", "AI service is temporarily unavailable") from None
    log.info("ai model=%s seconds=%.1f tokens=%s", kwargs["model"], monotonic() - start, result.usage.total_tokens)
    return result


def embed(text):
    size = settings.embedding_dimensions
    if settings.ai_mode == "live":
        return openai_call("embed", model=model_name(), input=text, dimensions=size).data[0].embedding
    vector = [0.0] * size
    for word in words(text):
        vector[int(hashlib.sha256(word.encode()).hexdigest()[:8], 16) % size] += 1
    norm = math.sqrt(sum(v * v for v in vector)) or 1
    return [v / norm for v in vector]


def content(course):
    return f"{course.title}. {course.description} {course.level}"


def index_course(db, course_id):
    """Never fails the caller: a course is saved even if embedding breaks."""
    try:
        course = db.get(Course, course_id)
        digest = hashlib.sha256(content(course).encode()).hexdigest()
        row = db.get(CourseEmbedding, course_id)
        if row and row.content_hash == digest and row.model == model_name():
            return
        db.merge(CourseEmbedding(course_id=course_id, model=model_name(), content_hash=digest, embedding=embed(content(course))))
        db.commit()
    except Exception as exc:
        db.rollback()
        log.warning("embedding failed for %s: %s", course_id, type(exc).__name__)


def find(db, text, limit):
    query = embed(text)
    rows = db.execute(select(Course, CourseEmbedding.embedding).join(CourseEmbedding, CourseEmbedding.course_id == Course.id).where(CourseEmbedding.model == model_name()))
    scored = [(sum(a * b for a, b in zip(query, vector)), course) for course, vector in rows]
    scored = sorted((s for s in scored if s[0] >= settings.search_min_score), key=lambda s: (-s[0], s[1].id))
    return [{"courseId": c.id, "title": c.title, "score": round(score, 3)} for score, c in scored[:limit]]


def public(course):
    return {"id": course.id, "title": course.title, "description": course.description, "credits": course.credits, "level": course.level}


class Item(BaseModel):
    courseId: str
    reason: str = Field(max_length=300)


class Items(BaseModel):
    recommendations: list[Item] = Field(min_length=1, max_length=5)


class Answer(BaseModel):
    answer: str = Field(min_length=1, max_length=2000)


def chat(data, schema, valid=lambda result: True):
    system = Path(__file__).with_name("prompts").joinpath("advisor.md").read_text(encoding="utf-8")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": json.dumps(data, ensure_ascii=False)}]
    for _ in range(2):
        reply = openai_call("chat", model=settings.openai_model, messages=messages, max_tokens=600, response_format={"type": "json_object"})
        try:
            result = schema.model_validate_json(reply.choices[0].message.content or "")
            if valid(result):
                return result
        except ValueError:
            pass
    raise ServiceError("AI_BAD_RESPONSE", "AI returned an invalid answer")


def limited(user: CurrentUser):
    queue, now = calls[user.id], monotonic()
    while queue and now - queue[0] >= 60:
        queue.popleft()
    if len(queue) >= 10:
        raise HTTPException(429, "Too many AI requests", headers={"Retry-After": str(int(60 - (now - queue[0])) + 1)})
    queue.append(now)
    return user


router = APIRouter(tags=["ai"])


class Interests(BaseModel):
    interests: str = Field(min_length=3, max_length=500)


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@router.get("/search")
def search(db: SessionDep, q: str = Query(min_length=2, max_length=200), limit: int = Query(5, ge=1, le=10), user=Depends(limited)):
    return find(db, q, limit)


@router.post("/ai/recommend")
def recommend(data: Interests, db: SessionDep, user=Depends(limited)):
    taken = set(db.scalars(select(Enrollment.course_id).where(Enrollment.student_id == user.student_id)))
    courses = [c for c in db.scalars(select(Course).order_by(Course.likes.desc(), Course.id)) if c.id not in taken]
    if not courses:
        items = []
    elif settings.ai_mode == "live":
        ids = {c.id for c in courses}

        def valid(result):
            chosen = [i.courseId for i in result.recommendations]
            return len(chosen) == len(set(chosen)) and set(chosen) <= ids

        items = chat({"task": "recommend", "interests": data.interests, "courses": [public(c) for c in courses]}, Items, valid).recommendations
    else:
        wanted = set(words(data.interests))
        best = sorted(courses, key=lambda c: -len(wanted & set(words(content(c)))))[:3]
        items = [Item(courseId=c.id, reason=("Matches: " + ", ".join(sorted(wanted & set(words(content(c))))))[:300] if wanted & set(words(content(c))) else "Popular course") for c in best]
    return {"recommendations": items, "mode": settings.ai_mode, "model": settings.openai_model if settings.ai_mode == "live" else "mock"}


@router.post("/ai/ask")
def ask(data: Question, db: SessionDep, user=Depends(limited)):
    sources = find(db, data.question, 4)
    if not sources:
        return {"answer": NO_COURSES, "sources": []}
    if settings.ai_mode != "live":
        return {"answer": "Подходящие курсы: " + ", ".join(s["title"] for s in sources), "sources": sources}
    courses = [public(db.get(Course, s["courseId"])) for s in sources]
    return {"answer": chat({"task": "ask", "question": data.question, "courses": courses}, Answer).answer, "sources": sources}
