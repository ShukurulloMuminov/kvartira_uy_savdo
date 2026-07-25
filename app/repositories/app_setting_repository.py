from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.database.models.app_setting import AppSetting
from app.repositories.base_repository import BaseRepository


class AppSettingRepository(BaseRepository[AppSetting]):
    model = AppSetting

    async def get_value(self, key: str) -> str | None:
        result = await self.session.execute(
            select(AppSetting.value).where(AppSetting.key == key)
        )
        return result.scalar_one_or_none()

    async def set_value(self, key: str, value: str) -> None:
        stmt = pg_insert(AppSetting).values(key=key, value=value)
        stmt = stmt.on_conflict_do_update(index_elements=["key"], set_={"value": value})
        await self.session.execute(stmt)
        await self.session.flush()

    async def get_all(self) -> dict[str, str]:
        result = await self.session.execute(select(AppSetting))
        return {row.key: row.value for row in result.scalars().all()}
