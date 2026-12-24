from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Role, Student
from app.auth.rbac import require_roles, get_current_user
from app.services.debts import calculate_debts
from app.services.reports import student_report, group_report

router = APIRouter(tags=["reports"])


@router.get("/debts/my")
def my_debts(user=Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(Student).filter_by(user_id=user["sub"]).first()
    if not s:
        raise HTTPException(403, "Только для студентов")
    return calculate_debts(db, s.id)


@router.get("/reports/student/{sid}")
def student_rep(sid: int, db: Session = Depends(get_db),
                user=Depends(require_roles(Role.ADMIN, Role.TEACHER))):
    return student_report(db, sid)


@router.get("/reports/group/{gid}")
def group_rep(gid: int, db: Session = Depends(get_db),
              user=Depends(require_roles(Role.ADMIN, Role.TEACHER))):
    return group_report(db, gid)