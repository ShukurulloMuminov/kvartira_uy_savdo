# 🏠 Telegram Ko'chmas Mulk Boti

OLX/UyBor uslubidagi to'liq qidiruv va e'lon tizimi — aiogram 3.x, PostgreSQL, Redis, Clean Architecture asosida.

## Ishga tushirish (Docker orqali — tavsiya etiladi)

1. `.env.example` faylini `.env` ga nusxalang va qiymatlarni to'ldiring:
   ```bash
   cp .env .env
   ```
   Eng muhim qiymatlar:
   - `BOT_TOKEN` — @BotFather'dan olingan token
   - `ADMIN_IDS` — o'zingizning telegram_id (vergul bilan bir nechtasi)
   - `SPONSOR_CHANNEL_ID` va `SPONSOR_CHANNEL_USERNAME` — **majburiy obuna** uchun homiy kanal
     > ⚠️ Bot bu kanalda **admin** bo'lishi shart, aks holda obunani tekshira olmaydi.

2. Konteynerlarni ishga tushiring:
   ```bash
   cd docker
   docker compose up -d --build
   docker compose run --rm migrate   # birinchi marta jadvallarni yaratish
   ```

3. Loglarni kuzatish:
   ```bash
   docker compose logs -f bot
   ```

## Lokal ishga tushirish (Docker'siz)

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# PostgreSQL va Redis alohida ishga tushirilgan bo'lishi kerak
alembic revision --autogenerate -m "init"
alembic upgrade head

python -m app.main
```

## Loyiha strukturasi

To'liq arxitektura tavsifi va har bir qatlamning vazifasi uchun
`real_estate_bot_architecture.md` hujjatiga qarang (loyiha bilan birga yuborilgan).

Qisqacha:
```
app/
  bot/            → handlers, middlewares, filters, keyboards, states (Presentation)
  services/       → biznes logika (Application layer)
  repositories/   → DB bilan ishlash (Infrastructure layer)
  database/       → ORM modellar, engine, Unit of Work
  schemas/        → Pydantic DTO/validatsiya
  utils/          → yordamchi funksiyalar, konstantalar
  config/         → .env sozlamalari, logging
  scheduler/      → APScheduler fon vazifalari
migrations/       → Alembic migratsiyalari
docker/           → Dockerfile, docker-compose.yml
```

## Majburiy obuna (Sponsor Channel Gate)

`SubscriptionMiddleware` barcha update'larni to'sib, foydalanuvchi `.env` dagi
`SPONSOR_CHANNEL_ID` kanaliga a'zo bo'lmaguncha botning asosiy funksiyalariga
kirishga ruxsat bermaydi. To'liq mexanizm arxitektura hujjatining 13-bo'limida
yozilgan.

Vaqtincha o'chirish uchun `.env` da:
```
FORCE_SUBSCRIBE_ENABLED=false
```

## Migratsiya yaratish

Model o'zgartirgandan keyin:
```bash
alembic revision --autogenerate -m "tavsif"
alembic upgrade head
```

## Testlar

```bash
pytest tests/
```

## Kengaytirish

- Celery'ga o'tish: `app/scheduler/` qatlamini almashtiring, `services/` tegilmaydi.
- Web/Mobile API: `app/api/` papkasi ochib FastAPI ulang, mavjud `services/`
  qatlamini to'g'ridan-to'g'ri import qiling (framework-agnostik yozilgan).
- Elasticsearch qidiruv: `SearchService.search()` implementatsiyasini almashtiring,
  metod imzosi o'zgarmaydi.
