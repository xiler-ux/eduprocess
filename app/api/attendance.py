from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Attendance, Student, Role
from app.schemas import AttendanceIn
from app.auth.rbac import require_roles, get_current_user

router = APIRouter(prefix="/attendance", tags=["attendance"])


@router.post("", status_code=201)
def mark(data: AttendanceIn, db: Session = Depends(get_db),
         user=Depends(require_roles(Role.ADMIN, Role.TEACHER))):
    a = Attendance(**data.dict())
    db.add(a)
    db.commit()
    db.refresh(a)
    return {"id": a.id}


@router.get("/my")
def my_attendance(user=Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(Student).filter_by(user_id=user["sub"]).first()
    if not s:
        return []
    rows = db.query(Attendance).filter_by(student_id=s.id).all()
    return [{"date": r.date.isoformat(), "status": r.status.value,
             "discipline_id": r.discipline_id} for r in rows]