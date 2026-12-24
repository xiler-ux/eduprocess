from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Discipline, Role
from app.schemas import DisciplineIn
from app.auth.rbac import require_roles

router = APIRouter(prefix="/disciplines", tags=["disciplines"])


@router.post("", status_code=201)
def create_discipline(data: DisciplineIn, db: Session = Depends(get_db),
                      user=Depends(require_roles(Role.ADMIN, Role.TEACHER))):
    d = Discipline(**data.dict())
    db.add(d)
    db.commit()
    db.refresh(d)
    return {"id": d.id, "name": d.name}


@router.get("")
def list_disciplines(db: Session = Depends(get_db),
                     user=Depends(require_roles(Role.ADMIN, Role.TEACHER))):
    return [{"id": d.id, "name": d.name, "code": d.code,
             "group_id": d.group_id, "teacher_id": d.teacher_id}
            for d in db.query(Discipline).all()]