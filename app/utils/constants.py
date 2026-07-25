from __future__ import annotations

import enum


class UserRole(str, enum.Enum):
    GUEST = "guest"
    USER = "user"
    MODERATOR = "moderator"
    ADMIN = "admin"


class ListingCategory(str, enum.Enum):
    APARTMENT = "apartment"
    HOUSE = "house"
    LAND = "land"
    COMMERCIAL = "commercial"
    OTHER = "other"


class DealType(str, enum.Enum):
    SALE = "sale"
    RENT = "rent"


class Currency(str, enum.Enum):
    UZS = "uzs"
    USD = "usd"


class ListingStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING = "pending"
    ACTIVE = "active"
    REJECTED = "rejected"
    EXPIRED = "expired"
    DEACTIVATED = "deactivated"
    DELETED = "deleted"


CATEGORY_LABELS: dict[str, str] = {
    ListingCategory.APARTMENT: "🏢 Kvartira",
    ListingCategory.HOUSE: "🏡 Hovli",
    ListingCategory.LAND: "🌳 Yer",
    ListingCategory.COMMERCIAL: "🏬 Tijorat",
    ListingCategory.OTHER: "📦 Boshqa",
}

DEAL_TYPE_LABELS: dict[str, str] = {
    DealType.SALE: "💰 Sotiladi",
    DealType.RENT: "🔑 Ijaraga",
}

CURRENCY_LABELS: dict[str, str] = {
    Currency.UZS: "so'm",
    Currency.USD: "$",
}

STATUS_LABELS: dict[str, str] = {
    ListingStatus.DRAFT: "Qoralama",
    ListingStatus.PENDING: "⏳ Moderatsiyada",
    ListingStatus.ACTIVE: "✅ Faol",
    ListingStatus.REJECTED: "❌ Rad etilgan",
    ListingStatus.EXPIRED: "⌛ Muddati tugagan",
    ListingStatus.DEACTIVATED: "⏸ Faolsizlantirilgan",
    ListingStatus.DELETED: "🗑 O'chirilgan",
}

PROVINCES: list[str] = [
    "Toshkent shahri",
    "Toshkent viloyati",
    "Andijon",
    "Farg'ona",
    "Namangan",
    "Samarqand",
    "Buxoro",
    "Qashqadaryo",
    "Surxondaryo",
    "Navoiy",
    "Xorazm",
    "Jizzax",
    "Sirdaryo",
    "Qoraqalpog'iston",
]

DISTRICTS_BY_PROVINCE: dict[str, list[str]] = {
    "Toshkent shahri": [
        "Bektemir", "Chilonzor", "Yashnobod", "Mirobod", "Mirzo Ulug'bek",
        "Olmazor", "Sergeli", "Shayxontohur", "Uchtepa", "Yakkasaroy",
        "Yunusobod", "Yangihayot",
    ],
    "Toshkent viloyati": [
        "Bekobod tumani", "Bo'ka", "Chinoz", "Qibray", "Ohangaron",
        "Oqqo'rg'on", "Parkent", "Piskent", "Quyi Chirchiq", "O'rta Chirchiq",
        "Yuqori Chirchiq", "Yangiyo'l tumani", "Zangiota",
        "Nurafshon shahri", "Angren shahri", "Bekobod shahri",
        "Chirchiq shahri", "Olmaliq shahri", "Yangiyo'l shahri",
    ],
    "Andijon": [
        "Andijon shahri", "Andijon tumani", "Asaka", "Baliqchi", "Bo'z",
        "Buloqboshi", "Izboskan", "Jalaquduq", "Xo'jaobod", "Qo'rg'ontepa",
        "Marhamat", "Oltinko'l", "Paxtaobod", "Shahrixon", "Ulug'nor",
        "Xonobod shahri",
    ],
    "Farg'ona": [
        "Farg'ona shahri", "Farg'ona tumani", "Beshariq", "Bog'dod",
        "Buvayda", "Dang'ara", "Furqat", "Qo'shtepa", "Quva",
        "Quvasoy shahri", "Rishton", "So'x", "Toshloq", "Uchko'prik",
        "O'zbekiston tumani", "Yozyovon", "Marg'ilon shahri", "Qo'qon shahri",
    ],
    "Namangan": [
        "Namangan shahri", "Namangan tumani", "Chortoq", "Chust",
        "Kosonsoy", "Mingbuloq", "Norin", "Pop", "To'raqo'rg'on",
        "Uchqo'rg'on", "Uychi", "Yangiqo'rg'on",
    ],
    "Samarqand": [
        "Samarqand shahri", "Samarqand tumani", "Bulung'ur", "Ishtixon",
        "Jomboy", "Kattaqo'rg'on shahri", "Kattaqo'rg'on tumani",
        "Qo'shrabot", "Narpay", "Nurobod", "Oqdaryo", "Payariq",
        "Pastdarg'om", "Paxtachi", "Toyloq", "Urgut",
    ],
    "Buxoro": [
        "Buxoro shahri", "Buxoro tumani", "G'ijduvon", "Jondor",
        "Kogon shahri", "Kogon tumani", "Qorako'l", "Qorovulbozor",
        "Peshku", "Romitan", "Shofirkon", "Vobkent", "Olot",
    ],
    "Qashqadaryo": [
        "Qarshi shahri", "Qarshi tumani", "Kasbi", "Kitob", "Koson",
        "Chiroqchi", "Dehqonobod", "G'uzor", "Mirishkor", "Muborak",
        "Nishon", "Shahrisabz shahri", "Shahrisabz tumani", "Yakkabog'",
        "Kamashi",
    ],
    "Surxondaryo": [
        "Termiz shahri", "Termiz tumani", "Angor", "Bandixon", "Boysun",
        "Denov", "Jarqo'rg'on", "Muzrabot", "Oltinsoy", "Qiziriq",
        "Qumqo'rg'on", "Sariosiyo", "Sherobod", "Shorchi", "Uzun",
    ],
    "Navoiy": [
        "Navoiy shahri", "Navoiy tumani", "Karmana", "Konimex",
        "Qiziltepa", "Xatirchi", "Nurota", "Tomdi", "Uchquduq",
        "Zarafshon shahri",
    ],
    "Xorazm": [
        "Urganch shahri", "Urganch tumani", "Bog'ot", "Gurlan",
        "Xiva shahri", "Xiva tumani", "Xazorasp", "Qo'shko'pir",
        "Shovot", "Yangiariq", "Yangibozor",
    ],
    "Jizzax": [
        "Jizzax shahri", "Jizzax tumani", "Arnasoy", "Baxmal", "Do'stlik",
        "Forish", "G'allaorol", "Mirzachul", "Paxtakor", "Yangiobod",
        "Zarbdor", "Zafarobod", "Zomin",
    ],
    "Sirdaryo": [
        "Guliston shahri", "Guliston tumani", "Boyovut", "Mirzaobod",
        "Oqoltin", "Sardoba", "Sayxunobod", "Sirdaryo tumani", "Xovos",
        "Yangiyer shahri", "Shirin shahri",
    ],
    "Qoraqalpog'iston": [
        "Nukus shahri", "Nukus tumani", "Amudaryo", "Beruniy", "Chimboy",
        "Ellikqal'a", "Kegeyli", "Mo'ynoq", "Qanliko'l", "Qorao'zak",
        "Qo'ng'irot", "Shumanay", "Taxtako'pir", "To'rtko'l", "Xo'jayli",
    ],
}
