from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Assignment, Discipline, Student, Role, Submission
from app.schemas import AssignmentIn, SubmissionIn
from app.auth.rbac import require_roles, get_current_user

router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.post("/{discipline_id}/assignments", status_code=201)
def create_assignment(discipline_id: int, data: AssignmentIn,
                      db: Session = Depends(get_db),
                      user=Depends(require_roles(Role.ADMIN, Role.TEACHER))):
    d = db.get(Discipline, discipline_id)
    if not d:
        raise HTTPException(404, "Дисциплина не найдена")
    a = Assignment(discipline_id=discipline_id, title=data.title,
                   type=data.type, max_score=data.max_score,
                   due_at=data.due_at, created_by=user["sub"])
    db.add(a)
    db.commit()
    db.refresh(a)
    return {"id": a.id, "title": a.title, "due_at": a.due_at}


@router.get("/my")
def my_assignments(user=Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(Student).filter_by(user_id=user["sub"]).first()
    if not s:
        return []
    assignments = (db.query(Assignment)
                   .join(Discipline, Assignment.discipline_id == Discipline.id)
                   .filter(Discipline.group_id == s.group_id).all())
    return [{"id": a.id, "title": a.title, "due_at": a.due_at,
             "max_score": a.max_score} for a in assignments]


@router.post("/{assignment_id}/submissions", status_code=201)
def submit(assignment_id: int, data: SubmissionIn,
           user=Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(Student).filter_by(user_id=user["sub"]).first()
    if not s:
        raise HTTPException(403, "Только для студентов")
    if not db.get(Assignment, assignment_id):
        raise HTTPException(404, "Задание не найдено")
    exists = db.query(Submission).filter_by(
        assignment_id=assignment_id, student_id=s.id).first()
    if exists:
        raise HTTPException(409, "Уже сдано")
    sub = Submission(assignment_id=assignment_id, student_id=s.id,
                     content=data.content)
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return {"submission_id": sub.id}