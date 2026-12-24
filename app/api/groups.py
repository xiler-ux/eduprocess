from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Group, Role
from app.schemas import GroupIn
from app.auth.rbac import require_roles

router = APIRouter(prefix="/groups", tags=["groups"])


@router.post("", status_code=201)
def create_group(data: GroupIn, db: Session = Depends(get_db),
                 user=Depends(require_roles(Role.ADMIN))):
    g = Group(name=data.name, year=data.year)
    db.add(g)
    db.commit()
    db.refresh(g)
    return {"id": g.id, "name": g.name, "year": g.year}


@router.get("")
def list_groups(db: Session = Depends(get_db),
                user=Depends(require_roles(Role.ADMIN, Role.TEACHER))):
    return [{"id": g.id, "name": g.name, "year": g.year}
            for g in db.query(Group).all()]