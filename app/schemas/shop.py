from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ShopSchema(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100)
    address: str = Field(min_length=5, max_length=255)

    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

    description: str = Field(default="", max_length=2000)
