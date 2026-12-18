import os
import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Role, User, Shop, Review
from app.security import hash_password

SHOPS_DATA = [
    (
        "Wаурма",
        "ул. Баумана, 33А",
        620,
        "классическая, опубликованное меню",
        "https://restaurantguru.ru/Waurma-Kazan/menu",
    ),
    (
        "Шаурма 24",
        "пр. Ибрагимова, 28к1",
        230,
        "классическая, онлайн-меню",
        "https://xn--80aafbg2bzayj.xn--p1ai/kazan/restaurant/shaurma_24_vjkrn/",
    ),
    (
        "MDoner",
        "ул. Мусина, 23Б",
        280,
        "классическая, онлайн-меню",
        "https://xn--80aafbg2bzayj.xn--p1ai/kazan/restaurant/mdoner_awjdn/",
    ),
    (
        "Sofra Kebab",
        "ул. Университетская, 5/37",
        299,
        "шаурма с фри, онлайн-меню",
        "https://xn--80aafbg2bzayj.xn--p1ai/kazan/restaurant/sofra_kebab_universitetskaya_5_37/",
    ),
    (
        "Та самая Шаурма",
        "ул. Адоратского, 15А/1",
        270,
        "классика, архивное меню",
        "https://restaurantguru.ru/Ta-Samaya-Shaurma-Kazan/menu",
    ),
    (
        "Та самая Шаурма",
        "ул. Юлиуса Фучика, 64к1",
        None,
        "",
        "Карточка организации, Ta Samaya Shaurma, Google Maps (адрес)",
    ),
    (
        "Красти Крабс",
        "ул. Фатыха Амирхана, 18А",
        299,
        "классическая, онлайн-меню",
        "https://xn--80aafbg2bzayj.xn--p1ai/kazan/restaurant/krasti_krabs_shaurma_marshala_chujkova_49a/",
    ),
    (
        "Шаурма & Гриль",
        "ул. Волгоградская, 37А",
        360,
        "классическая, меню от 16.06.2025",
        "https://o-eda-dostavka.ru/goroda/kazan/rest/shaurma__gril_volgogradskaya_37/",
    ),
    (
        "Doner Box",
        "ул. Московская, 31",
        None,
        "",
        "https://www.restoclub.ru/kzn/place/doner-box",
    ),
    (
        "Shaurma City",
        "ул. Пушкина, 17",
        219,
        "классическая, архивное меню 2021 года",
        "https://vkus-eda-dostavka.ru/kazan/shaurma_city",
    ),
    (
        "Sofra Kebab",
        "ул. Баумана, 51",
        None,
        "",
        "Карточка организации, Sofra Kebab, Google Maps (адрес)",
    ),
    (
        "Шаурма гриль",
        "ул. Адоратского, 24",
        None,
        "",
        "Карточка организации, Shaurma Gril', Google Maps (адрес)",
    ),
    (
        "Шаурма 24",
        "ул. Татарстан, 7А",
        None,
        "",
        "Карточка организации, Шаурма 24 на вывеске Wаурма, Google Maps (адрес)",
    ),
    (
        "Грильбосс",
        "ул. Островского, 37/5",
        720,
        "татарская шаурма, данные меню из карточки",
        "Карточка организации, Gastrobar Gril'boss, Google Maps (адрес и меню)",
    ),
    (
        "Шаурма №1",
        "ул. Юлиуса Фучика, 105А",
        None,
        "",
        "https://yandex.com/maps/org/shaurma_1/96241809589/",
    ),
    (
        "Шаурма №1",
        "ул. Юлиуса Фучика, 34/1",
        None,
        "",
        "https://kazan.spravka.city/company/shaurma-1-37",
    ),
    (
        "Шаурма №1",
        "ул. Нурсултана Назарбаева, 10",
        None,
        "",
        "https://kazan.ayle.ru/v-kazani/388011-shaurma-1/",
    ),
    (
        "Шаурма №1",
        "ул. Хайдара Бигичева, 2А",
        420,
        "классическая, меню от 16.01.2026",
        "https://o-eda-dostavka.ru/goroda/kazan/rest/shaurma_nomer1/",
    ),
    (
        "Шаурикс",
        "ул. Сафиуллина, 5",
        None,
        "",
        "https://yandex.com/maps/org/shauriks/107248067764/",
    ),
    (
        "Doner City",
        "ул. Восстания, 1",
        180,
        "классическая, архивное онлайн-меню",
        "https://vkus-eda-dostavka.ru/kazan/doner_city",
    ),
    (
        "Doner City",
        "ул. Нариманова, 72/52",
        210,
        "классическая, онлайн-меню",
        "https://eda7.ru/kazan/rest/doner-ity/",
    ),
    (
        "Шаурма Shop",
        "ул. Адоратского, 12к2",
        None,
        "",
        "https://yandex.com/maps/org/shaurma_shop/130616922278/menu/",
    ),
    (
        "Shaurma City",
        "ул. Абсалямова, 14",
        None,
        "",
        "https://restorandia.com/kazan/dostavka/shaurma",
    ),
    (
        "Шаверма гриль",
        "ул. Адоратского, 10Ак1",
        410,
        "оригинальная, онлайн-меню",
        "https://xn--80aafbg2bzayj.xn--p1ai/kazan/restaurant/shaverma_gril_3rmqn/",
    ),
]

REVIEW_TEXTS = {
    1: [
        "В тестовом сценарии блюдо не понравилось.",
        "Тестовая минимальная оценка вкуса.",
    ],
    2: [
        "В тестовом сценарии хотелось бы больше начинки.",
        "Тестовая оценка: не устроило сочетание ингредиентов.",
    ],
    3: [
        "Обычная шаурма, без особых впечатлений.",
        "Нейтральная оценка: вкус на любителя.",
        "Неплохо, но есть куда расти.",
    ],
    4: [
        "Хорошее сочетание мяса и овощей.",
        "Понравилась порция, соуса достаточно.",
        "Удобный вариант для быстрого перекуса.",
    ],
    5: [
        "Сочная начинка и вкусный соус.",
        "Отличное сочетание ингредиентов.",
        "Понравились хрустящий лаваш и размер порции.",
    ],
}


def get_or_create(db, model, defaults=None, **filters):
    obj = db.scalar(select(model).filter_by(**filters))
    if obj is None:
        obj = model(**filters, **(defaults or {}))
        db.add(obj)
        db.flush()
    return obj


def seed_users(db, role):
    users = []
    for number in range(1, 31):
        username = f"demo_patrol_{number:02d}"
        user = db.scalar(select(User).where(User.username == username))
        if user is None:
            user = get_or_create(
                db,
                User,
                username=username,
                defaults={
                    "password_hash": hash_password(
                        os.getenv("SEED_DEMO_PASSWORD", "demo12345")
                    ),
                    "role_id": role.id,
                },
            )
        elif user.role_id != role.id:
            raise RuntimeError(f"Account {username} already exists with another role")
        users.append(user)
    return users


def seed_shops(db):
    shops = []
    for name, street, price, price_note, source in SHOPS_DATA:
        address = f"Казань, {street}"
        names = [name, "Sofa Kebab"] if name == "Sofra Kebab" else [name]
        if name == "Wаурма":
            names += ["Waurma"]
        shop = db.scalar(
            select(Shop).where(Shop.name.in_(names), Shop.address == address)
        )
        if shop is None:
            value = price if price is not None else 350
            note = (
                f"Цена: {price_note}; могла измениться."
                if price is not None
                else "Цена условная, только для тестирования."
            )
            shop = get_or_create(
                db,
                Shop,
                name=name,
                address=address,
                defaults={
                    "price": Decimal(value),
                    "description": f"{note} Источник: {source}",
                },
            )
        shops.append(shop)
    return shops


def seed_reviews(db, users, shops):
    rng = random.Random(42)
    base_date = datetime(2026, 12, 8, 12, tzinfo=timezone.utc)
    count = 0
    for shop in shops:
        reviewers = rng.sample(users, k=rng.randint(4, 8))
        for user in reviewers:
            rating = rng.choices([1, 2, 3, 4, 5], weights=[1, 2, 4, 6, 7])[0]
            comment = "[ДЕМО] " + rng.choice(REVIEW_TEXTS[rating])
            created_at = base_date - timedelta(
                days=rng.randint(0, 90), hours=rng.randint(0, 23)
            )
            get_or_create(
                db,
                Review,
                user_id=user.id,
                shop_id=shop.id,
                defaults={
                    "rating": rating,
                    "comment": comment,
                    "created_at": created_at,
                },
            )
            count += 1
    return count


def seed():
    with SessionLocal.begin() as db:
        user_role = get_or_create(db, Role, name="user")
        admin_role = get_or_create(db, Role, name="admin")
        for username, role, env, default in [
            ("admin", admin_role, "SEED_ADMIN_PASSWORD", "admin123"),
            ("inspector", user_role, "SEED_INSPECTOR_PASSWORD", "user123"),
        ]:
            if db.scalar(select(User).where(User.username == username)) is None:
                get_or_create(
                    db,
                    User,
                    username=username,
                    defaults={
                        "password_hash": hash_password(os.getenv(env, default)),
                        "role_id": role.id,
                    },
                )
        users = seed_users(db, user_role)
        shops = seed_shops(db)
        count = seed_reviews(db, users, shops)
    print(
        f"Seed complete: {len(shops)} shops, {len(users)} demo users, {count} demo review pairs."
    )


if __name__ == "__main__":
    seed()
