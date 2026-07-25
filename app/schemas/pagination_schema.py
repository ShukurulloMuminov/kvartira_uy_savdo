from __future__ import annotations

from pydantic import BaseModel


class PageInfo(BaseModel):
    page: int = 1
    page_size: int = 5

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size
