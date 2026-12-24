import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from app.models import User, Group, Student, Discipline, Assignment, Role
from app.auth.security import hash_password

SQLALCHEMY_TEST_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(bind=engine, autoflush=False)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function", autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


def _login(client, email, pwd):
    r = client.post("/auth/login", json={"email": email, "password": pwd})
    return r.json()["access_token"]


@pytest.fixture
def seed(client):
    db = TestingSession()
    admin = User(email="a@t.t", password_hash=hash_password("a"),
                 full_name="Admin", role=Role.ADMIN)
    teacher = User(email="t@t.t", password_hash=hash_password("t"),
                   full_name="Teacher", role=Role.TEACHER)
    student_u = User(email="s@t.t", password_hash=hash_password("s"),
                     full_name="Student", role=Role.STUDENT)
    db.add_all([admin, teacher, student_u])
    db.flush()

    g = Group(name="G1", year=2024)
    db.add(g)
    db.flush()

    s = Student(user_id=student_u.id, group_id=g.id, student_card_no="S1")
    db.add(s)
    db.flush()

    d = Discipline(name="Math", code="M1", teacher_id=teacher.id,
                   group_id=g.id, semester=1)
    db.add(d)
    db.flush()

    from datetime import datetime, timedelta
    a = Assignment(discipline_id=d.id, title="HW1", max_score=100,
                   due_at=datetime.utcnow() + timedelta(days=5),
                   created_by=teacher.id)
    db.add(a)
    db.commit()

    class H:
        pass
    h = H()
    h.admin_headers = {"Authorization": "Bearer " + _login(client, "a@t.t", "a")}
    h.teacher_headers = {"Authorization": "Bearer " + _login(client, "t@t.t", "t")}
    h.student_headers = {"Authorization": "Bearer " + _login(client, "s@t.t", "s")}
    h.assignment_id = a.id
    h.student_id = s.id
    return h