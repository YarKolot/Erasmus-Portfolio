from aiogram.fsm.state import State, StatesGroup


class BotStates(StatesGroup):
    decide_saved_data = State()
    waiting_for_name = State()
    waiting_for_telegram = State()
    waiting_for_delivery_method = State()
    waiting_for_inpost_email = State()
    waiting_for_inpost_phone = State()
    waiting_for_inpost_locker = State()
    waiting_for_inpost_first_name = State()
    waiting_for_inpost_last_name = State()
    waiting_for_home_first_name = State()
    waiting_for_home_last_name = State()
    waiting_for_home_address = State()
    waiting_for_home_phone = State()
    confirm_form = State()
    waiting_for_codes = State()
    confirm_order = State()
