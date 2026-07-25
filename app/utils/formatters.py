from __future__ import annotations

from decimal import Decimal, InvalidOperation

from app.database.models.listing import Listing
from app.utils.constants import (
    CATEGORY_LABELS,
    CURRENCY_LABELS,
    DEAL_TYPE_LABELS,
    STATUS_LABELS,
)


def format_price(price, currency) -> str:
    # `price` FSM state'dan kelganda str bo'lishi mumkin (masalan "650000"),
    # DB'dan kelganda esa Decimal. Ikkalasini ham xavfsiz qayta ishlaymiz.
    try:
        price_decimal = Decimal(str(price))
    except (InvalidOperation, TypeError):
        price_decimal = Decimal("0")

    formatted = f"{price_decimal:,.0f}".replace(",", " ")
    return f"{formatted} {CURRENCY_LABELS.get(currency, currency)}"


def format_listing_card(listing: Listing, views_count: int = 0) -> str:
    """E'lon uchun HTML formatidagi to'liq matn (Telegram parse_mode=HTML)."""
    category = CATEGORY_LABELS.get(listing.category, listing.category)
    deal = DEAL_TYPE_LABELS.get(listing.deal_type, listing.deal_type)
    price = format_price(listing.price, listing.currency)

    lines = [
        f"{'⭐️ PREMIUM' if listing.is_premium else ''}",
        f"<b>{category} | {deal}</b>",
        f"📍 {listing.province}, {listing.district}"
        + (f", {listing.neighborhood}" if listing.neighborhood else ""),
    ]
    if listing.rooms:
        lines.append(f"🚪 {listing.rooms} xona")
    if listing.floor and listing.total_floors:
        lines.append(f"🏢 {listing.floor}/{listing.total_floors} qavat")
    lines.append(f"📐 {listing.area} m²")
    lines.append(f"💰 <b>{price}</b>")
    lines.append("")
    lines.append(listing.description[:500])
    lines.append("")
    lines.append(f"👁 {views_count} marta ko'rilgan")

    return "\n".join(line for line in lines if line is not None)


def format_listing_short(listing: Listing) -> str:
    price = format_price(listing.price, listing.currency)
    status = STATUS_LABELS.get(listing.status, listing.status)
    return f"#{listing.id} | {listing.province}, {listing.district} | {price} | {status}"
