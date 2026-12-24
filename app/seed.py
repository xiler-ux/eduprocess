from datetime import datetime, timedelta
from app.database import SessionLocal
from app.models import (User, Group, Student, Discipline, Assignment, Role,
                        AssignmentType)
from app.auth.security import hash_password


def run():
    db = SessionLocal()
    if db.query(User).filter_by(email="admin@edu.example.com").first():
        print("Seed уже выполнен")
        return

    admin = User(email="admin@edu.example.com", password_hash=hash_password("admin"),
                 full_name="Admin", role=Role.ADMIN)
    teacher = User(email="teacher@edu.example.com", password_hash=hash_password("teacher"),
                   full_name="Иван Петров", role=Role.TEACHER)
    student_u = User(email="student@edu.example.com", password_hash=hash_password("student"),
                     full_name="Анна Смирнова", role=Role.STUDENT)
    db.add_all([admin, teacher, student_u])
    db.flush()

    group = Group(name="ИС-21", year=2021)
    db.add(group)
    db.flush()

    student = Student(user_id=student_u.id, group_id=group.id,
                      student_card_no="SC-001")
    db.add(student)
    db.flush()

    disc = Discipline(name="Программирование", code="PRG101",
                      teacher_id=teacher.id, group_id=group.id, semester=1)
    db.add(disc)
    db.flush()

    now = datetime.utcnow()
    a1 = Assignment(discipline_id=disc.id, title="Лаба 1",
                    type=AssignmentType.PRACTICE, max_score=100,
                    due_at=now + timedelta(days=7), created_by=teacher.id)
    a2 = Assignment(discipline_id=disc.id, title="ДЗ 1",
                    type=AssignmentType.HOMEWORK, max_score=50,
                    due_at=now - timedelta(days=1), created_by=teacher.id)
    db.add_all([a1, a2])
    db.commit()
    print("Seed завершён: admin/teacher/student созданы")


if __name__ == "__main__":
    run()