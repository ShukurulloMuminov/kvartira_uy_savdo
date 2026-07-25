from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel

from app.utils.constants import DealType, ListingCategory


class SearchFilters(BaseModel):
    province: str | None = None
    district: str | None = None
    category: ListingCategory | None = None
    deal_type: DealType | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    rooms: int | None = None
    min_area: Decimal | None = None
    max_area: Decimal | None = None
    only_premium: bool = False
    keyword: str | None = None
