from __future__ import annotations

import math


def total_pages(total_items: int, page_size: int) -> int:
    if total_items <= 0:
        return 1
    return math.ceil(total_items / page_size)


def clamp_page(page: int, total: int) -> int:
    return max(1, min(page, total))
