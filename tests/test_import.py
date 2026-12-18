from decimal import Decimal

import pytest

from app.services.import_shops import parse_csv


def test_valid_csv():
    content = (
        "name,address,price,description\n" "Demo Shop,Test Street 10,250.00,Test"
    ).encode("utf-8")

    shops = parse_csv(content)

    assert len(shops) == 1
    assert shops[0].name == "Demo Shop"
    assert shops[0].price == Decimal("250.00")


def test_invalid_csv_header():
    content = b"title,location,cost\nShop,Street,100"

    with pytest.raises(ValueError):
        parse_csv(content)


def test_invalid_csv_price():
    content = b"name,address,price,description\n" b"Demo Shop,Test Street 10,-250,Test"

    with pytest.raises(ValueError):
        parse_csv(content)


def test_empty_csv():
    content = b"name,address,price,description\n"

    with pytest.raises(ValueError):
        parse_csv(content)
