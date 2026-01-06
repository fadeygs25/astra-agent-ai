from datetime import datetime, timedelta
from typing import Any, Dict, Optional, cast

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bool(pwd_context.verify(plain_password, hashed_password))


def get_password_hash(password: str) -> str:
    return str(pwd_context.hash(password))


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    if not settings.SECRET_KEY:
        raise ValueError("SECRET_KEY must be set in environment variables")

    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return str(encoded_jwt)


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        if not settings.SECRET_KEY:
            return None
        payload = cast(Dict[str, Any], jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"]))
        return payload
    except JWTError:
        return None
