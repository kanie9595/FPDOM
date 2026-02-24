from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import JSONResponse
from sqlmodel import Session, select
from ..db import engine
from ..models import User
from ..security import verify_password, get_password_hash
from ..services.audit import log
from ..models import AuditAction

router = APIRouter()

@router.post('/login')
async def api_login(request: Request, username: str = Form(...), password: str = Form(...)):
    with Session(engine) as session:
        user = session.exec(select(User).where(User.username == username)).first()
        if not user or not verify_password(password, user.hashed_password):
            return JSONResponse({'error': 'invalid'}, status_code=401)
        request.session['user_id'] = user.id
        log(user.id, AuditAction.LOGIN, 'User', user.id)
        return {'id': user.id, 'username': user.username, 'role': user.role}

@router.post('/logout')
async def api_logout(request: Request):
    uid = request.session.get('user_id')
    request.session.clear()
    if uid:
        log(uid, AuditAction.LOGOUT, 'User', uid)
    return {'ok': True}

@router.get('/me')
async def me(request: Request):
    uid = request.session.get('user_id')
    if not uid:
        return JSONResponse({'error': 'unauth'}, status_code=401)
    with Session(engine) as session:
        user = session.get(User, uid)
        return {'id': user.id, 'username': user.username, 'role': user.role}
