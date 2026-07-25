from aiogram.fsm.state import State, StatesGroup


class SearchFlow(StatesGroup):
    choosing_province = State()
    choosing_district = State()
    choosing_category = State()
    choosing_deal_type = State()
    choosing_keyword = State()
    choosing_price_range = State()
    choosing_rooms = State()
    browsing_results = State()
