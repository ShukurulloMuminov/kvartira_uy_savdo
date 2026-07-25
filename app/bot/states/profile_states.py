from aiogram.fsm.state import State, StatesGroup


class ProfileEdit(StatesGroup):
    waiting_phone = State()
    waiting_fullname = State()


class ReportFlow(StatesGroup):
    waiting_reason = State()
