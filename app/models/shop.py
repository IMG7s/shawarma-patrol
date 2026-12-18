from sqlalchemy import String, Text, Numeric, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from decimal import Decimal

from app.database import Base


class Shop(Base):
    __tablename__ = "shops"

    __table_args__ = (CheckConstraint("price >= 0", name="check_shop_price"),)

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)

    description: Mapped[str | None] = mapped_column(Text)

    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
