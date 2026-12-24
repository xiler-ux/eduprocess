from datetime import datetime
import enum
from sqlalchemy import (Column, Integer, String, ForeignKey, DateTime,
                        Float, Enum, UniqueConstraint, CheckConstraint)
from sqlalchemy.orm import relationship
from app.database import Base


class Role(str, enum.Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"


class AssignmentType(str, enum.Enum):
    HOMEWORK = "homework"
    PRACTICE = "practice"


class AttendanceStatus(str, enum.Enum):
    PRESENT = "present"
    ABSENT = "absent"
    EXCUSED = "excused"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(Enum(Role), nullable=False)


class Group(Base):
    __tablename__ = "groups"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    year = Column(Integer, nullable=False)


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    group_id = Column(Integer, ForeignKey("groups.id"))
    student_card_no = Column(String, unique=True)
    user = relationship("User")
    group = relationship("Group")


class Discipline(Base):
    __tablename__ = "disciplines"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    code = Column(String, unique=True)
    teacher_id = Column(Integer, ForeignKey("users.id"))
    group_id = Column(Integer, ForeignKey("groups.id"))
    semester = Column(Integer)


class Assignment(Base):
    __tablename__ = "assignments"
    id = Column(Integer, primary_key=True)
    discipline_id = Column(Integer, ForeignKey("disciplines.id"), nullable=False)
    title = Column(String, nullable=False)
    type = Column(Enum(AssignmentType), default=AssignmentType.HOMEWORK)
    max_score = Column(Float, nullable=False, default=100)
    due_at = Column(DateTime, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"))
    __table_args__ = (CheckConstraint("max_score > 0", name="ck_max_score"),)


class Submission(Base):
    __tablename__ = "submissions"
    id = Column(Integer, primary_key=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"))
    student_id = Column(Integer, ForeignKey("students.id"))
    submitted_at = Column(DateTime, default=datetime.utcnow)
    content = Column(String)
    __table_args__ = (
        UniqueConstraint("assignment_id", "student_id", name="uq_submission"),
    )


class Grade(Base):
    __tablename__ = "grades"
    id = Column(Integer, primary_key=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), unique=True)
    score = Column(Float, nullable=False)
    comment = Column(String)
    graded_by = Column(Integer, ForeignKey("users.id"))
    graded_at = Column(DateTime, default=datetime.utcnow)


class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True)
    discipline_id = Column(Integer, ForeignKey("disciplines.id"))
    student_id = Column(Integer, ForeignKey("students.id"))
    date = Column(DateTime, nullable=False)
    status = Column(Enum(AttendanceStatus), nullable=False)
    __table_args__ = (
        UniqueConstraint("discipline_id", "student_id", "date"),
    )