from aiogram.fsm.state import State, StatesGroup


class BotStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_delivery_method = State()
    waiting_for_phone = State()
    waiting_for_email = State()
    waiting_for_first_name = State()
    waiting_for_last_name = State()
    waiting_for_address = State()
    waiting_for_locker_address = State()
    confirm_form = State()
    waiting_for_codes = State()
    waiting_for_promocode = State()
