from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Use camelCase in JSON and snake_case inside Python."""

    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True, validate_by_alias=True, from_attributes=True)


Level = Literal["beginner", "intermediate", "advanced"]


class CourseOut(CamelModel):
    id: str
    title: str
    description: str
    credits: int
    is_elective: bool
    likes: int
    level: str


class CourseIn(CamelModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$")
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=1, max_length=10000)
    credits: int = Field(gt=0, le=100)
    is_elective: bool = False
    level: Level


class CourseUpdate(CamelModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=1, max_length=10000)
    credits: int = Field(gt=0, le=100)
    is_elective: bool
    level: Level


class StudentIn(CamelModel):
    name: str = Field(min_length=2)
    email: EmailStr


class RegisterIn(StudentIn):
    password: str = Field(min_length=15, max_length=128)


class StudentOut(StudentIn):
    id: int


class EnrollmentIn(CamelModel):
    course_id: str
    student_id: int


class EnrollmentOut(EnrollmentIn):
    id: int
    enrolled_at: datetime


class EnrollmentDetail(EnrollmentOut):
    course_title: str
    student_name: str


class CourseStats(CamelModel):
    course_id: str
    enrolled: int


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(CamelModel):
    id: int
    email: EmailStr
    role: str
    student_id: int | None
