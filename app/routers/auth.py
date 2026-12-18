import re

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError


from app.database import get_db
from app.models import User, Role
from app.security import verify_password, hash_password

router = APIRouter(prefix="/auth", tags=["Auth"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")


@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.scalar(select(User).where(User.username == username))

    if user is None or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Неверный логин или пароль."},
            status_code=401,
        )

    request.session.clear()
    request.session["user_id"] = user.id
    return RedirectResponse(url="/", status_code=303)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")


@router.post("/register")
def register(
    request: Request,
    username: str = Form(""),
    password: str = Form(""),
    password_confirm: str = Form(""),
    db: Session = Depends(get_db),
):
    username = username.strip()
    error = None

    if not re.fullmatch(r"[a-zA-Z0-9_]{3,30}", username):
        error = "Логин: от 3 до 30 букв, цифр или _"

    elif not 8 <= len(password) <= 128:
        error = "Пароль: от 8 до 128 символов"

    elif password != password_confirm:
        error = "Пароли не совпадают"

    elif db.scalar(select(User).where(User.username == username)):
        error = "Пользователь уже существует"

    if error:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": error},
            status_code=400,
        )

    role = db.scalar(select(Role).where(Role.name == "user"))

    if role is None:
        raise RuntimeError("Default role not found")

    user = User(
        username=username, password_hash=hash_password(password), role_id=role.id
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) != "23505":
            raise

        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Логин уже занят"},
            status_code=409,
        )

    return RedirectResponse("/auth/login", status_code=303)
