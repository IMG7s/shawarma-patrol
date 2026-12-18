from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Review, Shop, User, Role
from app.schemas.review import ReviewSchema

router = APIRouter(prefix="/shops/{shop_id}/reviews", tags=["Reviews"])


@router.post("/")
def save_review(
    request: Request,
    shop_id: int,
    rating: str = Form(""),
    comment: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if db.get(Shop, shop_id) is None:
        raise HTTPException(404, "Заведение не найдено")

    try:
        data = ReviewSchema(rating=rating, comment=comment)
    except ValidationError:
        request.session["review_error"] = "Проверьте оценку и текст отзыва"
        return RedirectResponse(f"/shops/{shop_id}", status_code=303)

    review = db.scalar(
        select(Review).where(Review.shop_id == shop_id, Review.user_id == user.id)
    )

    if review is None:
        review = Review(
            shop_id=shop_id, user_id=user.id, rating=data.rating, comment=data.comment
        )

        db.add(review)

    else:
        review.rating = data.rating
        review.comment = data.comment

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) != "23505":
            raise

        request.session["review_error"] = "Отзыв уже существует. Попробуйте снова."

    return RedirectResponse(f"/shops/{shop_id}", status_code=303)


@router.post("/{review_id}/delete")
def delete_review(
    shop_id: int,
    review_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    review = db.get(Review, review_id)

    if review is None or review.shop_id != shop_id:
        raise HTTPException(404, "Отзыв не найден")

    role = db.get(Role, user.role_id)

    admin = role is not None and role.name == "admin"

    if review.user_id != user.id and not admin:
        raise HTTPException(403, "Недостаточно прав")

    db.delete(review)
    db.commit()

    return RedirectResponse(f"/shops/{shop_id}", status_code=303)
