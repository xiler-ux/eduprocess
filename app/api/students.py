from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Student, Role
from app.schemas import StudentIn
from app.auth.security import hash_password
from app.auth.rbac import require_roles, get_current_user

router = APIRouter(prefix="/students", tags=["students"])


@router.post("", status_code=201)
def create_student(data: StudentIn, db: Session = Depends(get_db),
                   user=Depends(require_roles(Role.ADMIN))):
    if db.query(User).filter_by(email=data.email).first():
        raise HTTPException(400, "Email занят")
    u = User(email=data.email, password_hash=hash_password(data.password),
             full_name=data.full_name, role=Role.STUDENT)
    db.add(u)
    db.flush()
    s = Student(user_id=u.id, group_id=data.group_id,
                student_card_no=data.student_card_no)
    db.add(s)
    db.commit()
    db.refresh(s)
    return {"id": s.id, "user_id": u.id}


@router.get("/me")
def me(user=Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(Student).filter_by(user_id=user["sub"]).first()
    if not s:
        raise HTTPException(404, "Профиль студента не найден")
    return {"student_id": s.id, "group_id": s.group_id, "name": s.user.full_name}