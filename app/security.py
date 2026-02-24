from fastapi import Request, HTTPException, Depends
from passlib.context import CryptContext
from sqlmodel import Session, select
from .db import engine
from .models import User
from typing import Optional

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def authenticate_user(username: str, password: str) -> Optional[User]:
    with Session(engine) as session:
        user = session.exec(select(User).where(User.username == username)).first()
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

async def get_current_user(request: Request) -> Optional[User]:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    with Session(engine) as session:
        user = session.get(User, user_id)
        return user

async def require_user(user=Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user

async def require_role(role: str, user=Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401)
    if user.role != role and user.role != "admin":
        raise HTTPException(status_code=403)
    return user
