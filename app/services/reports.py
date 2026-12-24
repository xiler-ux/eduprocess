from sqlalchemy import select, func
from app.models import Submission, Grade, Assignment, Attendance, Student


def student_report(db, student_id: int) -> dict:
    grades = db.execute(
        select(Grade.score, Assignment.max_score, Assignment.title)
        .join(Submission, Grade.submission_id == Submission.id)
        .join(Assignment, Submission.assignment_id == Assignment.id)
        .where(Submission.student_id == student_id)
    ).all()

    total = sum(s for s, _, _ in grades)
    max_total = sum(m for _, m, _ in grades)
    avg = (total / max_total * 100) if max_total else 0.0

    att = db.execute(
        select(Attendance.status, func.count())
        .where(Attendance.student_id == student_id)
        .group_by(Attendance.status)
    ).all()

    return {
        "student_id": student_id,
        "grades": [{"title": t, "score": s, "max": m} for s, m, t in grades],
        "average_percent": round(avg, 2),
        "attendance": {str(st.value): cnt for st, cnt in att},
    }


def group_report(db, group_id: int) -> dict:
    students = db.query(Student).filter_by(group_id=group_id).all()
    ranking = []
    for s in students:
        r = student_report(db, s.id)
        ranking.append({
            "student_id": s.id,
            "name": s.user.full_name,
            "average_percent": r["average_percent"],
        })
    ranking.sort(key=lambda x: x["average_percent"], reverse=True)
    return {"group_id": group_id, "ranking": ranking}