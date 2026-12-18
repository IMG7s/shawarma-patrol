from fastapi import Request, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Role


def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")

    if user_id is None:
        raise HTTPException(status_code=401, detail="Необходимо авторизоваться")

    user = db.get(User, user_id)

    if user is None:
        request.session.clear()

        raise HTTPException(status_code=401, detail="Пользователь не найден")

    return user


def require_admin(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    role = db.get(Role, user.role_id)

    if role is None or role.name != "admin":
        raise HTTPException(status_code=403, detail="Недостаточно прав")

    return user
