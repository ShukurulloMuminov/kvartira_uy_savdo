from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.utils.constants import DealType, ListingCategory

if TYPE_CHECKING:
    from app.database.models.user import User


class SavedSearch(Base):
    """Foydalanuvchi saqlagan qidiruv filtri — yangi mos e'lon chiqsa xabar yuboriladi."""

    __tablename__ = "saved_searches"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    province: Mapped[str | None] = mapped_column(String(100), nullable=True)
    district: Mapped[str | None] = mapped_column(String(100), nullable=True)
    category: Mapped[ListingCategory | None] = mapped_column(nullable=True)
    deal_type: Mapped[DealType | None] = mapped_column(nullable=True)
    min_price: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    max_price: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    rooms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    user: Mapped["User"] = relationship(back_populates="saved_searches")
