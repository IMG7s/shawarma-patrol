from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from pydantic import ValidationError

from app.database import get_db
from app.models import Shop, User, Role, Review
from app.dependencies import require_admin
from app.schemas.shop import ShopSchema

from decimal import Decimal
from typing import Literal
from fastapi import Query

from app.services.catalog import get_catalog

router = APIRouter(prefix="/shops", tags=["Shops"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/search")
def search_shops(
    q: str = Query("", max_length=100),
    max_price: Decimal | None = Query(None, gt=0, le=Decimal("99999999.99")),
    min_rating: float | None = Query(None, ge=1, le=5),
    sort: Literal["rating", "price_asc", "price_desc", "name", "popular"] = "rating",
    db: Session = Depends(get_db),
):
    shops = get_catalog(db, q=q, max_price=max_price, min_rating=min_rating, sort=sort)

    return {
        "shops": [
            {
                "id": shop.id,
                "name": shop.name,
                "address": shop.address,
                "price": str(shop.price),
                "avg_rating": (
                    round(float(avg_rating), 1) if avg_rating is not None else None
                ),
                "reviews_count": review_count,
            }
            for shop, avg_rating, review_count in shops
        ]
    }


def get_shop(shop_id: int, db: Session):
    shop = db.get(Shop, shop_id)

    if shop is None:
        raise HTTPException(404, "Заведение не найдено")

    return shop


def is_admin(request: Request, db: Session):
    user_id = request.session.get("user_id")

    if user_id is None:
        return False

    user = db.get(User, user_id)

    if user is None:
        return False

    role = db.get(Role, user.role_id)

    return role is not None and role.name == "admin"


@router.get("/")
def shops_list(request: Request, db: Session = Depends(get_db)):
    shops = get_catalog(db)

    return templates.TemplateResponse(
        request=request,
        name="shops.html",
        context={"shops": shops, "is_admin": is_admin(request, db)},
    )


@router.get("/create")
def create_page(request: Request, admin: User = Depends(require_admin)):
    return templates.TemplateResponse(
        request=request, name="shop_form.html", context={"shop": {}, "shop_id": None}
    )


@router.post("/create")
def create_shop(
    request: Request,
    name: str = Form(""),
    address: str = Form(""),
    price: str = Form(""),
    description: str = Form(""),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    data = {
        "name": name,
        "address": address,
        "price": price,
        "description": description,
    }

    try:
        validated = ShopSchema(**data)

    except ValidationError:
        return templates.TemplateResponse(
            request=request,
            name="shop_form.html",
            context={
                "shop": data,
                "shop_id": None,
                "error": "Проверьте введённые данные",
            },
            status_code=400,
        )

    shop = Shop(**validated.model_dump())

    db.add(shop)
    db.commit()

    return RedirectResponse("/shops/", status_code=303)


@router.get("/{shop_id}")
def shop_detail(request: Request, shop_id: int, db: Session = Depends(get_db)):
    shop = get_shop(shop_id, db)

    reviews = db.execute(
        select(Review, User.username)
        .join(User, Review.user_id == User.id)
        .where(Review.shop_id == shop_id)
        .order_by(Review.created_at.desc())
    ).all()

    ratings = [review.rating for review, username in reviews]

    avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else None

    user_id = request.session.get("user_id")

    own_review = next(
        (review for review, username in reviews if review.user_id == user_id), None
    )

    return templates.TemplateResponse(
        request=request,
        name="shop_detail.html",
        context={
            "shop": shop,
            "reviews": reviews,
            "avg_rating": avg_rating,
            "own_review": own_review,
            "user_id": user_id,
            "is_admin": is_admin(request, db),
            "error": request.session.pop("review_error", None),
        },
    )


@router.get("/{shop_id}/edit")
def edit_page(
    request: Request,
    shop_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    shop = get_shop(shop_id, db)

    return templates.TemplateResponse(
        request=request,
        name="shop_form.html",
        context={"shop": shop, "shop_id": shop.id},
    )


@router.post("/{shop_id}/edit")
def edit_shop(
    request: Request,
    shop_id: int,
    name: str = Form(""),
    address: str = Form(""),
    price: str = Form(""),
    description: str = Form(""),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    shop = get_shop(shop_id, db)

    data = {
        "name": name,
        "address": address,
        "price": price,
        "description": description,
    }

    try:
        validated = ShopSchema(**data)

    except ValidationError:
        return templates.TemplateResponse(
            request=request,
            name="shop_form.html",
            context={
                "shop": data,
                "shop_id": shop_id,
                "error": "Проверьте введённые данные",
            },
            status_code=400,
        )

    for key, value in validated.model_dump().items():
        setattr(shop, key, value)

    db.commit()

    return RedirectResponse(f"/shops/{shop_id}", status_code=303)


@router.post("/{shop_id}/delete")
def delete_shop(
    shop_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)
):
    shop = get_shop(shop_id, db)

    db.delete(shop)
    db.commit()

    return RedirectResponse("/shops/", status_code=303)
