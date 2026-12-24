from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class GroupIn(BaseModel):
    name: str
    year: int


class StudentIn(BaseModel):
    email: EmailStr
    full_name: str
    password: str = "student"
    group_id: int
    student_card_no: str


class DisciplineIn(BaseModel):
    name: str
    code: str
    teacher_id: int
    group_id: int
    semester: int = 1


class AssignmentIn(BaseModel):
    title: str
    type: str = "homework"
    max_score: float = Field(gt=0, default=100)
    due_at: datetime


class SubmissionIn(BaseModel):
    content: str


class GradeIn(BaseModel):
    score: float = Field(ge=0)
    comment: Optional[str] = None


class AttendanceIn(BaseModel):
    discipline_id: int
    student_id: int
    date: datetime
    status: str