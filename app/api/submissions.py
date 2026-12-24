from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Submission, Assignment, Grade, Role
from app.schemas import GradeIn
from app.auth.rbac import require_roles
from app.services.grading import validate_grade

router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post("/{submission_id}/grade")
def set_grade(submission_id: int, data: GradeIn,
              db: Session = Depends(get_db),
              user=Depends(require_roles(Role.ADMIN, Role.TEACHER))):
    sub = db.get(Submission, submission_id)
    if not sub:
        raise HTTPException(404, "Сдача не найдена")
    a = db.get(Assignment, sub.assignment_id)
    validate_grade(data.score, a.max_score)

    grade = db.query(Grade).filter_by(submission_id=submission_id).first()
    if grade:
        grade.score = data.score
        grade.comment = data.comment
        grade.graded_by = user["sub"]
    else:
        grade = Grade(submission_id=submission_id, score=data.score,
                      comment=data.comment, graded_by=user["sub"])
        db.add(grade)
    db.commit()
    return {"id": grade.id, "score": grade.score}