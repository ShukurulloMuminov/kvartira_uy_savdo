from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.utils.constants import Currency, DealType, ListingCategory, ListingStatus

if TYPE_CHECKING:
    from app.database.models.user import User
    from app.database.models.listing_photo import ListingPhoto
    from app.database.models.favorite import Favorite
    from app.database.models.view import View
    from app.database.models.report import Report


class Listing(Base):
    __tablename__ = "listings"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    category: Mapped[ListingCategory] = mapped_column(Enum(ListingCategory, name="listing_category"), nullable=False)
    deal_type: Mapped[DealType] = mapped_column(Enum(DealType, name="deal_type"), nullable=False)

    province: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    district: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    neighborhood: Mapped[str] = mapped_column(String(150), nullable=True)
    address: Mapped[str] = mapped_column(String(255), nullable=True)

    rooms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    floor: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_floors: Mapped[int | None] = mapped_column(Integer, nullable=True)
    area: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    price: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[Currency] = mapped_column(Enum(Currency, name="currency"), default=Currency.USD, nullable=False)

    description: Mapped[str] = mapped_column(Text, nullable=False)

    latitude: Mapped[float | None] = mapped_column(nullable=True)
    longitude: Mapped[float | None] = mapped_column(nullable=True)

    status: Mapped[ListingStatus] = mapped_column(
        Enum(ListingStatus, name="listing_status"), default=ListingStatus.DRAFT, nullable=False, index=True
    )
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    owner: Mapped["User"] = relationship(back_populates="listings")
    photos: Mapped[list["ListingPhoto"]] = relationship(
        back_populates="listing", cascade="all, delete-orphan", order_by="ListingPhoto.order"
    )
    favorited_by: Mapped[list["Favorite"]] = relationship(back_populates="listing", cascade="all, delete-orphan")
    views: Mapped[list["View"]] = relationship(back_populates="listing", cascade="all, delete-orphan")
    reports: Mapped[list["Report"]] = relationship(back_populates="listing", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Listing id={self.id} status={self.status} price={self.price}{self.currency}>"
