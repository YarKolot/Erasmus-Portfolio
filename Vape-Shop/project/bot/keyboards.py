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
    fill_text = f"{t(lang, 'buttons', 'fill_form')} {t(lang, 'buttons', status_key)}"

    if catalog_url:
        catalog_button = InlineKeyboardButton(text=t(lang, "buttons", "catalog"), url=catalog_url)
    else:
        catalog_button = InlineKeyboardButton(text=t(lang, "buttons", "catalog"), callback_data="catalog_unavailable")

    menu_rows = [
        [catalog_button],
        [InlineKeyboardButton(text=fill_text, callback_data="show_form")],
        [InlineKeyboardButton(text=t(lang, "buttons", "cart"), callback_data="show_cart")],
        [InlineKeyboardButton(text=t(lang, "buttons", "make_order"), callback_data="make_order")],
    ]

    if tg_channel_url:
        menu_rows.append([InlineKeyboardButton(text=t(lang, "buttons", "tg_channel"), url=tg_channel_url)])

    menu_rows.append([InlineKeyboardButton(text=t(lang, "buttons", "restart"), callback_data="restart")])

    return InlineKeyboardMarkup(inline_keyboard=menu_rows)


def required_form_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "buttons", "go_fill_form"), callback_data="start_fill_form")],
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


def delivery_method_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "buttons", "delivery_pickup"), callback_data="delivery_pickup")],
            [InlineKeyboardButton(text=t(lang, "buttons", "delivery_home"), callback_data="delivery_home")],
            [InlineKeyboardButton(text=t(lang, "buttons", "delivery_inpost"), callback_data="delivery_inpost")],
        ]
    )


def confirm_order_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "buttons", "yes"), callback_data="confirm_order_send")],
            [InlineKeyboardButton(text=t(lang, "buttons", "no"), callback_data="order_codes_again")],
        ]
    )
