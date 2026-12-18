from decimal import Decimal

from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models import Shop, Review


def get_catalog(
    db: Session,
    q: str = "",
    max_price: Decimal | None = None,
    min_rating: float | None = None,
    sort: str = "rating",
):
    avg_rating = func.avg(Review.rating)
    review_count = func.count(Review.id)

    stmt = (
        select(Shop, avg_rating.label("avg_rating"), review_count.label("review_count"))
        .outerjoin(Review, Review.shop_id == Shop.id)
        .group_by(Shop.id)
    )

    q = q.strip()

    if q:
        stmt = stmt.where(
            or_(
                Shop.name.icontains(q, autoescape=True),
                Shop.address.icontains(q, autoescape=True),
            )
        )

    if max_price is not None:
        stmt = stmt.where(Shop.price <= max_price)

    if min_rating is not None:
        stmt = stmt.having(avg_rating >= min_rating)

    sorting = {
        "rating": avg_rating.desc().nulls_last(),
        "price_asc": Shop.price.asc(),
        "price_desc": Shop.price.desc(),
        "name": Shop.name.asc(),
        "popular": review_count.desc(),
    }

    stmt = stmt.order_by(sorting.get(sort, sorting["rating"]), Shop.id)

    return db.execute(stmt).all()
