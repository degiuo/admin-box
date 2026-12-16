from fastapi import APIRouter, Depends, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from fastapi import Request

from app.core.database import get_db
from app import models
from app.core.security import hash_password, verify_password, create_access_token
from app.core.templating import templates

router = APIRouter()

@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")


@router.post("/login")
def login_submit(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not verify_password(password, user.password_hash):
        return RedirectResponse(url="/login?error=1", status_code=303)
    token = create_access_token({"sub": str(user.id), "role": user.role})
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="access_token", value=token, httponly=True, max_age=60*60*24*7)
    return response


@router.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("access_token")
    return response


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")


@router.post("/register")
def register_submit(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.username == username).first():
        return RedirectResponse(url="/register?error=exists", status_code=303)
    user = models.User(
        username=username,
        password_hash=hash_password(password),
        role="user"
    )
    db.add(user)
    db.commit()
    return RedirectResponse(url="/login", status_code=303)


@router.get("/setup-admins")
def setup_admins(db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.role == "admin").count() >= 2:
        return {"message": "Админы уже существуют"}
    admins = [
        ("admin1", "admin1pass"),
        ("admin2", "admin2pass"),
    ]
    for username, password in admins:
        if not db.query(models.User).filter(models.User.username == username).first():
            db.add(models.User(
                username=username,
                password_hash=hash_password(password),
                role="admin",
                is_active=True
            ))
    db.commit()
    return {"message": "Создано 2 админа: admin1 / admin1pass, admin2 / admin2pass"}