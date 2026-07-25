from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field, field_validator, model_validator

from app.utils.constants import Currency, DealType, ListingCategory


class ListingCreateSchema(BaseModel):
    category: ListingCategory
    deal_type: DealType
    province: str
    district: str
    neighborhood: str | None = None
    address: str | None = None
    rooms: int | None = Field(default=None, ge=1, le=20)
    floor: int | None = Field(default=None, ge=0, le=200)
    total_floors: int | None = Field(default=None, ge=1, le=200)
    area: Decimal = Field(gt=0, le=100_000)
    price: Decimal = Field(gt=0, le=100_000_000_000)
    currency: Currency
    description: str = Field(min_length=10, max_length=2000)
    latitude: float | None = None
    longitude: float | None = None
    photo_file_ids: list[str] = Field(default_factory=list, max_length=10)

    @field_validator("description")
    @classmethod
    def description_must_be_clean(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Tavsif bo'sh bo'lishi mumkin emas")
        return v

    @field_validator("photo_file_ids")
    @classmethod
    def at_least_one_photo(cls, v: list[str]) -> list[str]:
        if len(v) < 1:
            raise ValueError("Kamida 1 ta rasm kerak")
        return v

    @model_validator(mode="after")
    def floor_cannot_exceed_total_floors(self) -> "ListingCreateSchema":
        if self.floor is not None and self.total_floors is not None:
            if self.floor > self.total_floors:
                raise ValueError(
                    f"Qavat raqami ({self.floor}) jami qavatlar sonidan "
                    f"({self.total_floors}) katta bo'lishi mumkin emas"
                )
        return self
