from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app import models
from app.core.security import decode_token

def get_current_user(request: Request, db: Session = Depends(get_db)) -> models.User | None:
    token = request.cookies.get("access_token")
    if not token:
        return None
    payload = decode_token(token)
    if not payload:
        return None
    user = db.query(models.User).filter(models.User.id == payload.get("sub")).first()
    if not user or not user.is_active:
        return None
    return user

def require_auth(user: models.User | None = Depends(get_current_user)) -> models.User:
    if not user:
        raise HTTPException(status_code=401, detail="Не авторизован")
    return user

def require_admin(user: models.User = Depends(require_auth)) -> models.User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Только для администраторов")
    return user