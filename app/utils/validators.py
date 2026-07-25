from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

PHONE_REGEX = re.compile(r"^\+?998\d{9}$")


def is_valid_phone(phone: str) -> bool:
    phone = phone.strip().replace(" ", "").replace("-", "")
    return bool(PHONE_REGEX.match(phone))


def normalize_phone(phone: str) -> str:
    phone = phone.strip().replace(" ", "").replace("-", "")
    if not phone.startswith("+"):
        phone = "+" + phone
    return phone


def parse_positive_decimal(raw: str) -> Decimal | None:
    raw = raw.strip().replace(",", ".").replace(" ", "")
    try:
        value = Decimal(raw)
    except InvalidOperation:
        return None
    if value <= 0:
        return None
    return value


def parse_positive_int(raw: str) -> int | None:
    raw = raw.strip()
    if not raw.isdigit():
        return None
    value = int(raw)
    if value <= 0:
        return None
    return value


def sanitize_text(raw: str, max_length: int = 2000) -> str:
    """Oddiy input tozalash — ortiqcha bo'sh joy, boshqaruv belgilarni olib tashlaydi."""
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", raw).strip()
    return cleaned[:max_length]
