import csv
from io import StringIO

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Shop
from app.schemas.shop import ShopSchema

REQUIRED_FIELDS = {"name", "address", "price", "description"}


def parse_csv(content: bytes):
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("Файл должен иметь кодировку UTF-8")

    reader = csv.DictReader(StringIO(text, newline=""), strict=True)

    shops = []

    try:
        fields = reader.fieldnames or []

        if set(fields) != REQUIRED_FIELDS or len(fields) != 4:
            raise ValueError(
                "Необходимые столбцы: " "name, address, price, description"
            )

        for row in reader:

            if len(shops) >= 1000:
                raise ValueError("Максимум 1000 заведений за один импорт")

            if None in row or None in row.values():
                raise ValueError(f"Некорректные столбцы: строка {reader.line_num}")

            try:
                shop = ShopSchema(**row)
                shops.append(shop)

            except ValidationError:
                raise ValueError(f"Некорректные данные: строка {reader.line_num}")

    except csv.Error:
        raise ValueError("Некорректный формат CSV")

    if not shops:
        raise ValueError("Файл не содержит заведений")

    return shops


def import_shops(db: Session, shops: list[ShopSchema]):
    existing = set(db.execute(select(Shop.name, Shop.address)).tuples().all())

    added = 0
    skipped = 0

    for data in shops:
        key = (data.name, data.address)

        if key in existing:
            skipped += 1
            continue

        shop = Shop(**data.model_dump())

        db.add(shop)
        existing.add(key)

        added += 1

    db.commit()

    return added, skipped
