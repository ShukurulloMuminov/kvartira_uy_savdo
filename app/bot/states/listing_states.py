from aiogram.fsm.state import State, StatesGroup


class ListingCreation(StatesGroup):
    """E'lon qo'shish jarayonining 15 bosqichi (arxitektura hujjatiga mos)."""

    waiting_category = State()
    waiting_deal_type = State()
    waiting_province = State()
    waiting_district = State()
    waiting_neighborhood = State()
    waiting_address = State()
    waiting_rooms = State()
    waiting_floor = State()
    waiting_total_floors = State()
    waiting_area = State()
    waiting_price = State()
    waiting_currency = State()
    waiting_description = State()
    waiting_location = State()
    waiting_photos = State()
    confirmation = State()
