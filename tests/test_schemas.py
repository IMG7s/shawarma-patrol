from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.shop import ShopSchema
from app.schemas.review import ReviewSchema


def test_valid_shop():
    shop = ShopSchema(
        name="Тестовое заведение",
        address="Тестовая улица, 10",
        price="250.00",
        description="Описание",
    )

    assert shop.price == Decimal("250.00")


@pytest.mark.parametrize("price", ["-100", "0", "abc", "12.345"])
def test_invalid_shop_price(price):
    with pytest.raises(ValidationError):
        ShopSchema(name="Тестовое заведение", address="Тестовая улица, 10", price=price)


def test_empty_shop_name():
    with pytest.raises(ValidationError):
        ShopSchema(name="   ", address="Тестовая улица, 10", price="250")


def test_valid_review():
    review = ReviewSchema(rating=5, comment="Хорошая шаурма")

    assert review.rating == 5


@pytest.mark.parametrize("rating", [0, 6, -1])
def test_invalid_review_rating(rating):
    with pytest.raises(ValidationError):
        ReviewSchema(rating=rating, comment="Тестовый отзыв")


def test_empty_review():
    with pytest.raises(ValidationError):
        ReviewSchema(rating=5, comment="   ")
