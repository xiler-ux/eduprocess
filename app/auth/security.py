from datetime import datetime, timedelta
from jose import jwt
import bcrypt
from app.config import settings


def hash_password(p: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(p.encode("utf-8"), salt).decode("utf-8")


def verify_password(p: str, h: str) -> bool:
    try:
        return bcrypt.checkpw(p.encode("utf-8"), h.encode("utf-8"))
    except Exception:
        return False


def create_token(user_id: int, role: str) -> str:
    payload = {
        "sub": str(user_id),          # <-- обязательно строка!
        "role": role,
        "exp": datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")


def decode_token(token: str) -> dict:
    data = jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=["HS256"],
        options={"verify_sub": False},   # <-- отключаем строгую проверку sub
    )
    return {"sub": int(data["sub"]), "role": data["role"]}