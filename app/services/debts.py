from datetime import datetime
from sqlalchemy import select
from app.models import Assignment, Submission, Grade, Discipline, Student


def calculate_debts(db, student_id: int) -> list[dict]:
    student = db.get(Student, student_id)
    if not student:
        return []
    now = datetime.utcnow()
    rows = db.execute(
        select(Assignment, Submission, Grade)
        .join(Discipline, Assignment.discipline_id == Discipline.id)
        .outerjoin(Submission, (Submission.assignment_id == Assignment.id)
                   & (Submission.student_id == student_id))
        .outerjoin(Grade, Grade.submission_id == Submission.id)
        .where(Discipline.group_id == student.group_id)
    ).all()

    debts = []
    for a, sub, g in rows:
        if g is not None:
            continue
        overdue = a.due_at < now
        if sub is None:
            reason = "не сдано" + (" и просрочено" if overdue else "")
        else:
            reason = "не проверено преподавателем"
        debts.append({
            "assignment_id": a.id,
            "title": a.title,
            "due_at": a.due_at.isoformat(),
            "overdue": overdue,
            "reason": reason,
        })
    return debts