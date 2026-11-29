from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from localization import t


def language_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t(lang, "buttons", "lang_ru"), callback_data="lang_ru"),
                InlineKeyboardButton(text=t(lang, "buttons", "lang_ua"), callback_data="lang_ua"),
            ]
            ,
            [
                InlineKeyboardButton(text=t(lang, "buttons", "lang_pl"), callback_data="lang_pl"),
                InlineKeyboardButton(text=t(lang, "buttons", "lang_en"), callback_data="lang_en"),
            ],
        ]
    )


def menu_button_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t(lang, "buttons", "menu"), callback_data="open_menu")]]
    )


def main_menu_keyboard(
    lang: str,
    form_completed: bool,
    catalog_url: str | None,
    tg_channel_url: str | None,
) -> InlineKeyboardMarkup:
    status_key = "status_done" if form_completed else "status_not_done"
    form_text = f"{t(lang, 'buttons', 'form')} {t(lang, 'buttons', status_key)}"

    if catalog_url:
        catalog_button = InlineKeyboardButton(text=t(lang, "buttons", "catalog"), url=catalog_url)
    else:
        catalog_button = InlineKeyboardButton(text=t(lang, "buttons", "catalog"), callback_data="catalog_unavailable")

    menu_rows = [
        [catalog_button],
        [InlineKeyboardButton(text=form_text, callback_data="show_form")],
        [InlineKeyboardButton(text=t(lang, "buttons", "make_order"), callback_data="make_order")],
        [InlineKeyboardButton(text=t(lang, "buttons", "instruction"), callback_data="instruction")],
        [InlineKeyboardButton(text=t(lang, "buttons", "promocode"), callback_data="promocode_menu")],
    ]

    if tg_channel_url:
        menu_rows.append([InlineKeyboardButton(text=t(lang, "buttons", "tg_channel"), url=tg_channel_url)])

    menu_rows.append([InlineKeyboardButton(text=t(lang, "buttons", "restart"), callback_data="restart")])

    return InlineKeyboardMarkup(inline_keyboard=menu_rows)


def instruction_keyboard(lang: str, support_url: str | None) -> InlineKeyboardMarkup:
    buttons: list[list[InlineKeyboardButton]] = []

    if support_url:
        buttons.append([InlineKeyboardButton(text=t(lang, "buttons", "support"), url=support_url)])
    else:
        buttons.append([InlineKeyboardButton(text=t(lang, "buttons", "support"), callback_data="support_unavailable")])

    buttons.append([InlineKeyboardButton(text=t(lang, "buttons", "back_to_menu"), callback_data="open_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def required_form_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "buttons", "fill_form"), callback_data="start_fill_form")],
            [InlineKeyboardButton(text=t(lang, "buttons", "back_to_menu"), callback_data="open_menu")],
        ]
    )


def confirm_form_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "buttons", "yes"), callback_data="confirm_form_yes")],
            [InlineKeyboardButton(text=t(lang, "buttons", "no"), callback_data="fill_form_again")],
        ]
    )


def saved_data_decision_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "buttons", "yes"), callback_data="use_saved_yes")],
            [InlineKeyboardButton(text=t(lang, "buttons", "no_fill_again"), callback_data="use_saved_no")],
        ]
    )


def promocode_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "buttons", "activate_promocode"), callback_data="promocode_activate")],
            [InlineKeyboardButton(text=t(lang, "buttons", "back_to_menu"), callback_data="open_menu")],
        ]
    )


def apply_promocodes_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "buttons", "apply_promocodes_yes"), callback_data="apply_promos_yes")],
            [InlineKeyboardButton(text=t(lang, "buttons", "apply_promocodes_no"), callback_data="apply_promos_no")],
        ]
    )


def delivery_method_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "buttons", "delivery_pickup"), callback_data="delivery_pickup")],
            [InlineKeyboardButton(text=t(lang, "buttons", "delivery_home"), callback_data="delivery_home")],
            [InlineKeyboardButton(text=t(lang, "buttons", "delivery_inpost"), callback_data="delivery_inpost")],
        ]
    )
