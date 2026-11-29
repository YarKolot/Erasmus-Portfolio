import time
import html
from urllib.parse import urlencode, urlparse

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from keyboards import (
    confirm_form_keyboard,
    confirm_order_keyboard,
    delivery_method_keyboard,
    language_keyboard,
    main_menu_keyboard,
    required_form_keyboard,
    saved_data_decision_keyboard,
)
from db import (
    create_order_from_cart,
    get_user_cart,
    get_user_cart_count,
    get_user_contact_data,
    get_user_language,
    save_user_profile,
    upsert_user,
)
from localization import cfg_int, cfg_str, t
from settings import get_site_catalog_url
from states import BotStates
from validation import (
    validate_email,
    validate_name,
    validate_order_codes,
    validate_phone,
    validate_plain_text,
    validate_telegram,
    normalize_plain_text,
)

router = Router()

# In-memory user language storage. Resets on bot restart.
user_languages: dict[int, str] = {}
CHANNEL_ID: int | None = None
user_data: dict[int, dict[str, str | bool | float]] = {}
ADMIN_IDS: set[int] = set()
DISPATCHER = None
SHUTDOWN_REQUESTED = False

SUPPORTED_LANGS = {"ru", "ua", "pl", "en"}


def set_channel_id(channel_id: int) -> None:
    global CHANNEL_ID
    CHANNEL_ID = channel_id


def set_admin_ids(admin_ids: set[int]) -> None:
    global ADMIN_IDS
    ADMIN_IDS = admin_ids


def set_runtime(dispatcher) -> None:
    global DISPATCHER
    DISPATCHER = dispatcher


def was_shutdown_requested() -> bool:
    return SHUTDOWN_REQUESTED


def _user_language(user_id: int) -> str:
    language = user_languages.get(user_id, "en")
    return language if language in SUPPORTED_LANGS else "en"


def _default_user_entry() -> dict[str, str | bool | float]:
    return {
        "form_completed": False,
        "name": "",
        "telegram": "",
        "phone": "",
        "email": "",
        "delivery_method_key": "",
        "delivery_method": "-",
        "address": "-",
        "locker_address": "-",
        "first_name": "-",
        "last_name": "-",
        "last_order_time": 0.0,
    }


def _user_entry(user_id: int) -> dict[str, str | bool | float]:
    if user_id not in user_data:
        user_data[user_id] = _default_user_entry()
    return user_data[user_id]


def _normalize_telegram_handle(value: str) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    return text if text.startswith("@") else f"@{text}"


def _hydrate_user_entry_from_db(user_id: int) -> None:
    profile = get_user_contact_data(user_id)
    entry = _user_entry(user_id)

    db_username = ""
    db_name = ""
    db_phone = ""
    db_email = ""
    db_method_key = ""
    db_address = ""
    db_locker_address = ""
    db_first_name = ""
    db_last_name = ""
    if profile:
        db_username = _normalize_telegram_handle(str(profile.get("username", "")))
        db_name = str(profile.get("name", "")).strip()
        db_phone = str(profile.get("phone", "")).strip()
        db_email = str(profile.get("email", "")).strip()
        db_method_key = _resolve_delivery_method_key(str(profile.get("delivery_method_key", "")))
        db_address = str(profile.get("address", "")).strip()
        db_locker_address = str(profile.get("locker_address", "")).strip()
        db_first_name = str(profile.get("first_name", "")).strip()
        db_last_name = str(profile.get("last_name", "")).strip()

    entry["telegram"] = db_username or str(entry.get("telegram", "")).strip()
    entry["name"] = db_name or str(entry.get("name", "")).strip()
    entry["phone"] = db_phone or str(entry.get("phone", "")).strip()
    entry["email"] = db_email or str(entry.get("email", "")).strip()

    if db_method_key:
        entry["delivery_method_key"] = db_method_key
        entry["delivery_method"] = _delivery_method_localized(_user_language(user_id), db_method_key) or str(
            entry.get("delivery_method", "-")
        ).strip()
    entry["address"] = db_address or str(entry.get("address", "-")).strip() or "-"
    entry["locker_address"] = db_locker_address or str(entry.get("locker_address", "-")).strip() or "-"
    entry["first_name"] = db_first_name or str(entry.get("first_name", "-")).strip() or "-"
    entry["last_name"] = db_last_name or str(entry.get("last_name", "-")).strip() or "-"

    entry["form_completed"] = bool(
        str(entry.get("name", "")).strip()
        and str(entry.get("phone", "")).strip()
        and str(entry.get("email", "")).strip()
    )


def _is_filled(value: str | bool | float | None) -> bool:
    text = str(value or "").strip()
    return bool(text and text != "-")


def _resolve_delivery_method_key(value: str) -> str:
    normalized = str(value).strip()
    if normalized in {"delivery_pickup", "delivery_home", "delivery_inpost"}:
        return normalized

    for language in SUPPORTED_LANGS:
        if normalized == t(language, "buttons", "delivery_pickup"):
            return "delivery_pickup"
        if normalized == t(language, "buttons", "delivery_home"):
            return "delivery_home"
        if normalized == t(language, "buttons", "delivery_inpost"):
            return "delivery_inpost"

    return ""


def _delivery_method_localized(lang: str, method_key: str) -> str:
    if method_key in {"delivery_pickup", "delivery_home", "delivery_inpost"}:
        return t(lang, "buttons", method_key)
    return ""


def _delivery_method_for_channel(method_key: str) -> str:
    if method_key == "delivery_pickup":
        return "Pickup"
    if method_key == "delivery_home":
        return "Home delivery"
    if method_key == "delivery_inpost":
        return "InPost"
    return "-"


def _build_user_summary_text(
    lang: str,
    *,
    name: str = "",
    telegram: str = "",
    phone: str = "",
    email: str = "",
    delivery_method: str = "",
    address: str = "",
    locker_address: str = "",
    first_name: str = "",
    last_name: str = "",
) -> str:
    lines: list[str] = []

    if _is_filled(name):
        lines.append(f"{t(lang, 'messages', 'label_name')}: {name}")
    if _is_filled(telegram):
        lines.append(f"{t(lang, 'messages', 'label_telegram')}: {telegram}")
    if _is_filled(phone):
        lines.append(f"{t(lang, 'messages', 'label_phone')}: {phone}")
    if _is_filled(email):
        lines.append(f"{t(lang, 'messages', 'label_email')}: {email}")
    if _is_filled(delivery_method):
        lines.append(f"{t(lang, 'messages', 'label_delivery_method')}: {delivery_method}")
    if _is_filled(address):
        lines.append(f"{t(lang, 'messages', 'label_address')}: {address}")
    if _is_filled(locker_address):
        lines.append(f"{t(lang, 'messages', 'label_locker_address')}: {locker_address}")
    if _is_filled(first_name):
        lines.append(f"{t(lang, 'messages', 'label_first_name')}: {first_name}")
    if _is_filled(last_name):
        lines.append(f"{t(lang, 'messages', 'label_last_name')}: {last_name}")

    return "\n".join(lines)


def _build_saved_summary_from_entry(lang: str, entry: dict[str, str | bool | float]) -> str:
    method_key = _resolve_delivery_method_key(
        str(entry.get("delivery_method_key", "")) or str(entry.get("delivery_method", ""))
    )
    delivery_method_localized = _delivery_method_localized(lang, method_key) or str(entry.get("delivery_method", "")).strip()
    return _build_user_summary_text(
        lang,
        name=str(entry.get("name", "")).strip(),
        telegram=str(entry.get("telegram", "")).strip(),
        phone=str(entry.get("phone", "")).strip(),
        email=str(entry.get("email", "")).strip(),
        delivery_method=delivery_method_localized,
        address=str(entry.get("address", "")).strip(),
        locker_address=str(entry.get("locker_address", "")).strip(),
        first_name=str(entry.get("first_name", "")).strip(),
        last_name=str(entry.get("last_name", "")).strip(),
    )


def _build_catalog_url_for_user(user_id: int) -> tuple[str | None, str]:
    base_url = get_site_catalog_url().strip()
    if not base_url:
        return None, ""

    separator = "&" if "?" in base_url else "?"
    user_url = f"{base_url}{separator}{urlencode({'tg': user_id})}"

    return user_url, user_url


async def _show_main_menu(message: Message, user_id: int, lang: str) -> None:
    completed = bool(_user_entry(user_id).get("form_completed", False))
    catalog_button_url, _ = _build_catalog_url_for_user(user_id)
    tg_channel_url = ""
    try:
        tg_channel_url = cfg_str("tg_channel_url").strip()
    except ValueError:
        tg_channel_url = ""
    if not tg_channel_url.startswith(("http://", "https://")):
        tg_channel_url = ""

    try:
        await message.answer(
            t(lang, "messages", "main_menu"),
            reply_markup=main_menu_keyboard(lang, completed, catalog_button_url, tg_channel_url or None),
        )
    except TelegramBadRequest:
        await message.answer(
            t(lang, "messages", "main_menu"),
            reply_markup=main_menu_keyboard(lang, completed, None, tg_channel_url or None),
        )


async def _send_form_summary(message: Message, state: FSMContext, lang: str) -> None:
    form_data = await state.get_data()
    method_key = _resolve_delivery_method_key(str(form_data.get("form_delivery_method_key", "")))
    method_localized = _delivery_method_localized(lang, method_key) or str(form_data.get("form_delivery_method", "")).strip()

    summary_lines = _build_user_summary_text(
        lang,
        name=str(form_data.get("form_display_name", "")).strip(),
        telegram=str(form_data.get("form_telegram_username", "")).strip(),
        phone=str(form_data.get("form_phone_number", "")).strip(),
        email=str(form_data.get("form_email", "")).strip(),
        delivery_method=method_localized,
        address=str(form_data.get("form_delivery_address", "")).strip(),
        locker_address=str(form_data.get("form_inpost_address", "")).strip(),
        first_name=str(form_data.get("form_first_name", "")).strip(),
        last_name=str(form_data.get("form_last_name", "")).strip(),
    )

    await state.set_state(BotStates.confirm_form)
    if summary_lines:
        await message.answer(f"{t(lang, 'messages', 'form_summary_title')}\n\n{summary_lines}")
    else:
        await message.answer(t(lang, "messages", "form_summary_empty"))
    await message.answer(
        t(lang, "messages", "ask_form_confirmation"),
        reply_markup=confirm_form_keyboard(lang),
    )


async def _is_processing(state: FSMContext) -> bool:
    data = await state.get_data()
    return bool(data.get("processing_lock", False))


async def _set_processing(state: FSMContext, value: bool) -> None:
    await state.update_data(processing_lock=value)


async def _reset_form_data(state: FSMContext, target: str) -> None:
    await state.clear()
    await state.update_data(
        form_target=target,
        form_display_name="",
        form_telegram_username="",
        form_delivery_method_key="",
        form_delivery_method="-",
        form_email="-",
        form_phone_number="-",
        form_first_name="-",
        form_last_name="-",
        form_inpost_address="-",
        form_delivery_address="-",
    )


async def _start_form_flow(message: Message, state: FSMContext, lang: str, target: str) -> None:
    await _reset_form_data(state, target)
    await state.set_state(BotStates.waiting_for_name)
    await message.answer(t(lang, "messages", "ask_name"))


async def _save_form_to_entry(state: FSMContext, user_id: int) -> None:
    data = await state.get_data()
    entry = _user_entry(user_id)

    delivery_method = str(data.get("form_delivery_method", "-")).strip() or "-"
    method_key = _resolve_delivery_method_key(str(data.get("form_delivery_method_key", "")) or delivery_method)
    address = str(data.get("form_delivery_address", "-")).strip() or "-"
    inpost_address = str(data.get("form_inpost_address", "-")).strip() or "-"

    entry["name"] = str(data.get("form_display_name", "")).strip()
    entry["telegram"] = str(data.get("form_telegram_username", "")).strip()
    entry["phone"] = str(data.get("form_phone_number", "-")).strip() or "-"
    entry["email"] = str(data.get("form_email", "-")).strip() or "-"
    entry["delivery_method"] = delivery_method
    entry["delivery_method_key"] = method_key
    entry["address"] = address if method_key == "delivery_home" else "-"
    entry["locker_address"] = inpost_address if method_key == "delivery_inpost" else "-"
    entry["first_name"] = str(data.get("form_first_name", "-")).strip() or "-"
    entry["last_name"] = str(data.get("form_last_name", "-")).strip() or "-"
    entry["form_completed"] = True

    save_user_profile(
        user_id,
        username=str(entry.get("telegram", "")).strip(),
        language=_user_language(user_id),
        name=str(entry.get("name", "")).strip(),
        phone=str(entry.get("phone", "")).strip(),
        email=str(entry.get("email", "")).strip(),
        delivery_method_key=method_key,
        address=str(entry.get("address", "-")).strip(),
        locker_address=str(entry.get("locker_address", "-")).strip(),
        first_name=str(entry.get("first_name", "-")).strip(),
        last_name=str(entry.get("last_name", "-")).strip(),
    )


async def _after_form_saved(message: Message, state: FSMContext, user_id: int, lang: str) -> None:
    data = await state.get_data()
    target = str(data.get("form_target", "menu"))
    await state.clear()

    if target == "order":
        if CHANNEL_ID is None:
            return
        await _submit_order(message, user_id, lang)
        return

    await message.answer(t(lang, "messages", "form_success"))
    await _show_main_menu(message, user_id, lang)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    if message.from_user is not None:
        user_id = message.from_user.id
        stored_lang = get_user_language(user_id)
        effective_lang = stored_lang if stored_lang in SUPPORTED_LANGS else _user_language(user_id)
        if effective_lang not in SUPPORTED_LANGS:
            effective_lang = "en"

        user_languages[user_id] = effective_lang
        upsert_user(
            user_id,
            username="",
            language=effective_lang,
        )
        _hydrate_user_entry_from_db(user_id)

        if stored_lang in SUPPORTED_LANGS:
            await message.answer(t(effective_lang, "messages", "welcome"), parse_mode="Markdown")
            await _show_main_menu(message, user_id, effective_lang)
            return

    await message.answer(t("ru", "messages", "select_language"), reply_markup=language_keyboard("ru"))


@router.message(Command("chatid"))
async def get_chat_id(message: Message) -> None:
    user_id = message.from_user.id if message.from_user else 0
    lang = _user_language(user_id)
    text = t(lang, "messages", "chat_id").format(chat_id=message.chat.id)
    await message.answer(text)


@router.message(Command(commands=["stop", "shutdown"], ignore_case=True))
async def stop_bot(message: Message, state: FSMContext) -> None:
    global SHUTDOWN_REQUESTED

    if message.from_user is None:
        return

    user_id = message.from_user.id
    chat_id = message.chat.id

    if CHANNEL_ID is None:
        return

    if chat_id != CHANNEL_ID or user_id not in ADMIN_IDS:
        return

    SHUTDOWN_REQUESTED = True
    await message.answer("Bot is shutting down gracefully...")

    await state.clear()
    user_data.clear()
    user_languages.clear()

    if DISPATCHER is not None:
        await DISPATCHER.stop_polling()


@router.callback_query(F.data.startswith("lang_"))
async def choose_language(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    await state.clear()
    language = callback.data.split("_", maxsplit=1)[1]
    if language not in SUPPORTED_LANGS:
        language = "en"

    user_id = callback.from_user.id
    user_languages[user_id] = language
    _user_entry(user_id)
    upsert_user(user_id, username="", language=language)
    _hydrate_user_entry_from_db(user_id)

    await callback.message.answer(t(language, "messages", "welcome"), parse_mode="Markdown")
    await _show_main_menu(callback.message, user_id, language)
    await callback.answer()


@router.callback_query(F.data == "open_menu")
async def open_menu(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    await state.clear()
    user_id = callback.from_user.id
    lang = _user_language(user_id)
    await _show_main_menu(callback.message, user_id, lang)
    await callback.answer()


@router.callback_query(F.data == "catalog_unavailable")
async def catalog_unavailable(callback: CallbackQuery) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    _, raw_catalog_url = _build_catalog_url_for_user(user_id)

    if raw_catalog_url:
        await callback.message.answer(raw_catalog_url)
    else:
        await _show_main_menu(callback.message, user_id, lang)
    await callback.answer()


@router.callback_query(F.data == "show_form")
async def show_form(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    await state.clear()
    user_id = callback.from_user.id
    lang = _user_language(user_id)
    _hydrate_user_entry_from_db(user_id)
    entry = _user_entry(user_id)

    if bool(entry.get("form_completed", False)):
        summary_lines = _build_saved_summary_from_entry(lang, entry)
        if summary_lines:
            await callback.message.answer(f"{t(lang, 'messages', 'saved_data_summary_title')}\n\n{summary_lines}")
        else:
            await callback.message.answer(t(lang, "messages", "form_summary_empty"))
        await callback.message.answer(
            t(lang, "messages", "form_actions_prompt"),
            reply_markup=required_form_keyboard(lang),
        )
        await callback.answer()
        return

    await callback.message.answer(
        t(lang, "messages", "form_required_start"),
        reply_markup=required_form_keyboard(lang),
    )
    await callback.answer()


@router.callback_query(F.data == "start_fill_form")
async def start_fill_form(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    lang = _user_language(callback.from_user.id)
    await _start_form_flow(callback.message, state, lang, target="menu")
    await callback.answer()


@router.message(BotStates.waiting_for_name)
async def process_name(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    user_id = message.from_user.id
    if await _is_processing(state):
        return
    await _set_processing(state, True)

    lang = _user_language(message.from_user.id)
    try:
        value = normalize_plain_text(message.text or "", max_len=80)
        if not validate_name(value):
            await message.answer(t(lang, "messages", "error_name_empty"))
            return

        await state.update_data(form_display_name=value)
        await state.set_state(BotStates.waiting_for_telegram)
        await message.answer(t(lang, "messages", "ask_telegram"))
    finally:
        await _set_processing(state, False)


@router.message(BotStates.waiting_for_telegram)
async def process_telegram(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    user_id = message.from_user.id
    if await _is_processing(state):
        return
    await _set_processing(state, True)

    lang = _user_language(user_id)
    try:
        value = normalize_plain_text(message.text or "", max_len=33)
        if not validate_telegram(value):
            await message.answer(
                t(lang, "messages", "error_telegram").format(min_tg_length=cfg_int("min_tg_length"))
            )
            return

        await state.update_data(form_telegram_username=value)
        await state.set_state(BotStates.waiting_for_delivery_method)
        await message.answer(
            t(lang, "messages", "ask_delivery_method"),
            reply_markup=delivery_method_keyboard(lang),
        )
    finally:
        await _set_processing(state, False)


@router.callback_query(BotStates.waiting_for_delivery_method, F.data.startswith("delivery_"))
async def process_delivery_method(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    lang = _user_language(callback.from_user.id)
    choice = callback.data

    if choice == "delivery_pickup":
        await state.update_data(
            form_delivery_method_key="delivery_pickup",
            form_delivery_method=t(lang, "buttons", "delivery_pickup"),
            form_delivery_address="-",
            form_inpost_address="-",
            form_email="-",
            form_phone_number="-",
            form_first_name="-",
            form_last_name="-",
        )
        await _send_form_summary(callback.message, state, lang)
    elif choice == "delivery_home":
        await state.update_data(
            form_delivery_method_key="delivery_home",
            form_delivery_method=t(lang, "buttons", "delivery_home"),
            form_inpost_address="-",
            form_email="-",
            form_phone_number="-",
            form_first_name="-",
            form_last_name="-",
        )
        await state.set_state(BotStates.waiting_for_home_first_name)
        await callback.message.answer(t(lang, "messages", "ask_delivery_first_name"))
    elif choice == "delivery_inpost":
        await state.update_data(
            form_delivery_method_key="delivery_inpost",
            form_delivery_method=t(lang, "buttons", "delivery_inpost"),
            form_delivery_address="-",
            form_email="-",
            form_phone_number="-",
            form_first_name="-",
            form_last_name="-",
            form_inpost_address="-",
        )
        await state.set_state(BotStates.waiting_for_inpost_email)
        await callback.message.answer(t(lang, "messages", "ask_email"))

    await callback.answer()


@router.message(BotStates.waiting_for_delivery_method)
async def process_delivery_method_message(message: Message) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    await message.answer(
        t(lang, "messages", "ask_delivery_method"),
        reply_markup=delivery_method_keyboard(lang),
    )


@router.message(BotStates.waiting_for_inpost_email)
async def process_inpost_email(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    value = normalize_plain_text(message.text or "", max_len=120)
    if not validate_email(value):
        await message.answer(t(lang, "messages", "error_email"))
        return

    await state.update_data(form_email=value)
    await state.set_state(BotStates.waiting_for_inpost_phone)
    await message.answer(t(lang, "messages", "ask_phone"))


@router.message(BotStates.waiting_for_inpost_phone)
async def process_inpost_phone(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    value = normalize_plain_text(message.text or "", max_len=20)
    if not validate_phone(value):
        await message.answer(t(lang, "messages", "error_phone"))
        return

    await state.update_data(form_phone_number=value)
    await state.set_state(BotStates.waiting_for_inpost_first_name)
    await message.answer(t(lang, "messages", "ask_inpost_first_name"))


@router.message(BotStates.waiting_for_inpost_locker)
async def process_inpost_locker(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    value = normalize_plain_text(message.text or "", max_len=180)
    if not validate_plain_text(value, max_len=180):
        await message.answer(t(lang, "messages", "error_locker_empty"))
        return

    await state.update_data(form_inpost_address=value)
    await _send_form_summary(message, state, lang)


@router.message(BotStates.waiting_for_inpost_first_name)
async def process_inpost_first_name(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    value = normalize_plain_text(message.text or "", max_len=80)
    if not validate_plain_text(value, max_len=80):
        await message.answer(t(lang, "messages", "error_name_empty"))
        return

    await state.update_data(form_first_name=value)
    await state.set_state(BotStates.waiting_for_inpost_last_name)
    await message.answer(t(lang, "messages", "ask_inpost_last_name"))


@router.message(BotStates.waiting_for_inpost_last_name)
async def process_inpost_last_name(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    value = normalize_plain_text(message.text or "", max_len=80)
    if not validate_plain_text(value, max_len=80):
        await message.answer(t(lang, "messages", "error_name_empty"))
        return

    await state.update_data(form_last_name=value)
    await state.set_state(BotStates.waiting_for_inpost_locker)
    await message.answer(t(lang, "messages", "ask_locker_address"))


@router.message(BotStates.waiting_for_home_first_name)
async def process_home_first_name(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    value = normalize_plain_text(message.text or "", max_len=80)
    if not validate_plain_text(value, max_len=80):
        await message.answer(t(lang, "messages", "error_name_empty"))
        return

    await state.update_data(form_first_name=value)
    await state.set_state(BotStates.waiting_for_home_last_name)
    await message.answer(t(lang, "messages", "ask_delivery_last_name"))


@router.message(BotStates.waiting_for_home_last_name)
async def process_home_last_name(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    value = normalize_plain_text(message.text or "", max_len=80)
    if not validate_plain_text(value, max_len=80):
        await message.answer(t(lang, "messages", "error_name_empty"))
        return

    await state.update_data(form_last_name=value)
    await state.set_state(BotStates.waiting_for_home_address)
    await message.answer(t(lang, "messages", "ask_delivery_address"))


@router.message(BotStates.waiting_for_home_address)
async def process_home_address(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    value = normalize_plain_text(message.text or "", max_len=180)
    if not validate_plain_text(value, max_len=180):
        await message.answer(t(lang, "messages", "error_address_empty"))
        return

    await state.update_data(form_delivery_address=value)
    await state.set_state(BotStates.waiting_for_home_phone)
    await message.answer(t(lang, "messages", "ask_contact_phone"))


@router.message(BotStates.waiting_for_home_phone)
async def process_home_phone(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    value = normalize_plain_text(message.text or "", max_len=20)
    if not validate_phone(value):
        await message.answer(t(lang, "messages", "error_phone"))
        return

    await state.update_data(form_phone_number=value)
    await _send_form_summary(message, state, lang)


@router.callback_query(F.data == "fill_form_again")
async def fill_form_again(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    lang = _user_language(callback.from_user.id)
    target = "menu"
    current_data = await state.get_data()
    if str(current_data.get("form_target", "menu")) == "order":
        target = "order"
    await callback.message.answer(t(lang, "messages", "refill_form_transition"))
    await _start_form_flow(callback.message, state, lang, target=target)
    await callback.answer()


def _is_profile_complete(profile: dict[str, str] | None) -> bool:
    if not profile:
        return False
    return bool(
        str(profile.get("name", "")).strip()
        and str(profile.get("phone", "")).strip()
        and str(profile.get("email", "")).strip()
    )


async def _submit_order(message: Message, user_id: int, lang: str) -> None:
    order_id, items = create_order_from_cart(user_id)
    if order_id <= 0 or not items:
        await message.answer(t(lang, "messages", "cart_empty"))
        await _show_main_menu(message, user_id, lang)
        return

    item_lines: list[str] = []
    total = 0.0
    for item in items:
        quantity = int(item.get("quantity", 0))
        name = str(item.get("name", "")).strip() or f"Product #{item.get('product_id')}"
        price = float(item.get("price", 0.0))
        total += quantity * price
        item_lines.append(f"{quantity} × {name} ({price:.2f})")

    items_block = "\n".join(f"- {line}" for line in item_lines)

    entry = _user_entry(user_id)
    profile = get_user_contact_data(user_id) or {}

    contact_name = str(entry.get("name", "")).strip() or str(profile.get("name", "")).strip() or "-"
    contact_phone = str(entry.get("phone", "")).strip() or str(profile.get("phone", "")).strip() or "-"
    contact_email = str(entry.get("email", "")).strip() or str(profile.get("email", "")).strip() or "-"
    contact_telegram = _normalize_telegram_handle(str(entry.get("telegram", "")).strip()) or "-"

    delivery_method = str(entry.get("delivery_method", "")).strip() or "-"
    delivery_address = str(entry.get("address", "")).strip() or "-"
    locker_address = str(entry.get("locker_address", "")).strip() or "-"
    first_name = str(entry.get("first_name", "")).strip() or "-"
    last_name = str(entry.get("last_name", "")).strip() or "-"

    order_text = (
        f"New DB order #{order_id}\n"
        f"User ID: {html.escape(str(user_id))}\n"
        f"Language: {html.escape(lang)}\n"
        f"Contact name: {html.escape(contact_name)}\n"
        f"Telegram: {html.escape(contact_telegram)}\n"
        f"Phone: {html.escape(contact_phone)}\n"
        f"Email: {html.escape(contact_email)}\n"
        f"Delivery method: {html.escape(delivery_method)}\n"
        f"Address: {html.escape(delivery_address)}\n"
        f"Locker address: {html.escape(locker_address)}\n"
        f"Recipient first name: {html.escape(first_name)}\n"
        f"Recipient last name: {html.escape(last_name)}\n\n"
        f"Items:\n{items_block}\n"
        f"\nTotal: {total:.2f}"
    )
    await message.bot.send_message(chat_id=CHANNEL_ID, text=order_text)

    entry["last_order_time"] = time.time()

    await message.answer(t(lang, "messages", "order_sent"))
    await _show_main_menu(message, user_id, lang)


@router.callback_query(F.data == "show_cart")
async def show_cart(callback: CallbackQuery) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    cart_rows = get_user_cart(user_id, language_code=lang)

    if not cart_rows:
        await callback.message.answer(t(lang, "messages", "cart_empty"))
        await _show_main_menu(callback.message, user_id, lang)
        await callback.answer()
        return

    lines = [f"{quantity} × {name}" for name, quantity in cart_rows]
    await callback.message.answer(f"{t(lang, 'messages', 'cart_title')}\n\n" + "\n".join(lines))
    await _show_main_menu(callback.message, user_id, lang)
    await callback.answer()


@router.callback_query(F.data == "make_order")
async def make_order(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    _hydrate_user_entry_from_db(user_id)
    entry = _user_entry(user_id)

    last_order_time = float(entry.get("last_order_time", 0.0))
    cooldown_seconds = cfg_int("order_cooldown_seconds")
    current_time = time.time()

    if current_time - last_order_time < cooldown_seconds:
        left_seconds = int(cooldown_seconds - (current_time - last_order_time))
        if left_seconds < 1:
            left_seconds = 1
        await state.clear()
        await callback.message.answer(
            t(lang, "messages", "cooldown_active").format(seconds=left_seconds)
        )
        await _show_main_menu(callback.message, user_id, lang)
        await callback.answer()
        return

    profile = get_user_contact_data(user_id)
    if not _is_profile_complete(profile):
        await state.clear()
        await callback.message.answer(
            t(lang, "messages", "form_required_before_order"),
            reply_markup=required_form_keyboard(lang),
        )
        await callback.answer()
        return

    cart_count = get_user_cart_count(user_id)
    if cart_count <= 0:
        await callback.message.answer(t(lang, "messages", "cart_empty"))
        await _show_main_menu(callback.message, user_id, lang)
        await callback.answer()
        return

    summary_lines = _build_saved_summary_from_entry(lang, entry)

    await state.clear()
    await state.set_state(BotStates.decide_saved_data)
    if summary_lines:
        await callback.message.answer(f"{t(lang, 'messages', 'saved_data_summary_title')}\n\n{summary_lines}")
    await callback.message.answer(
        t(lang, "messages", "ask_use_saved_data"),
        reply_markup=saved_data_decision_keyboard(lang),
    )
    await callback.answer()


@router.callback_query(BotStates.decide_saved_data, F.data == "use_saved_yes")
async def use_saved_yes(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    entry = _user_entry(user_id)

    if not bool(entry.get("form_completed", False)):
        await _start_form_flow(callback.message, state, lang, target="order")
        await callback.answer()
        return

    await state.clear()
    if CHANNEL_ID is None:
        await callback.answer()
        return

    await _submit_order(callback.message, user_id, lang)
    await callback.answer()


@router.callback_query(BotStates.decide_saved_data, F.data == "use_saved_no")
async def use_saved_no(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    lang = _user_language(callback.from_user.id)
    await callback.message.answer(t(lang, "messages", "refill_form_transition"))
    await _start_form_flow(callback.message, state, lang, target="order")
    await callback.answer()


@router.message(BotStates.decide_saved_data)
async def decide_saved_data_message(message: Message) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    entry = _user_entry(message.from_user.id)
    summary_lines = _build_saved_summary_from_entry(lang, entry)
    if summary_lines:
        await message.answer(f"{t(lang, 'messages', 'saved_data_summary_title')}\n\n{summary_lines}")
    await message.answer(
        t(lang, "messages", "ask_use_saved_data"),
        reply_markup=saved_data_decision_keyboard(lang),
    )


@router.callback_query(F.data == "confirm_form_yes")
async def confirm_form_yes(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    await _save_form_to_entry(state, user_id)
    await _after_form_saved(callback.message, state, user_id, lang)
    await callback.answer()


@router.message(BotStates.confirm_form)
async def confirm_form_message(message: Message) -> None:
    if message.from_user is None:
        return

    lang = _user_language(message.from_user.id)
    await message.answer(
        t(lang, "messages", "ask_form_confirmation"),
        reply_markup=confirm_form_keyboard(lang),
    )


@router.callback_query(F.data == "restart")
async def restart(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    user_id = callback.from_user.id
    await state.clear()
    user_data.pop(user_id, None)
    user_languages.pop(user_id, None)

    await callback.message.answer(
        t("ru", "messages", "select_language"),
        reply_markup=language_keyboard("ru"),
    )
    await callback.answer()


@router.callback_query(F.data == "order_codes_again")
async def order_codes_again(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    lang = _user_language(callback.from_user.id)
    await state.update_data(order_codes="")
    await state.set_state(BotStates.waiting_for_codes)
    await callback.message.answer(t(lang, "messages", "ask_order_codes_again"))
    await callback.answer()


@router.message(BotStates.waiting_for_codes)
async def process_order_codes(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    user_id = message.from_user.id
    if await _is_processing(state):
        return
    await _set_processing(state, True)

    lang = _user_language(user_id)
    try:
        raw_codes = str(message.text or "")
        codes_lines = [line.strip() for line in raw_codes.splitlines() if line.strip()]
        codes = "\n".join(codes_lines)
        max_codes_len = cfg_int("max_order_codes_length")
        if len(codes) > max_codes_len:
            codes = codes[:max_codes_len]

        is_valid, reason = validate_order_codes(codes)
        if not is_valid:
            if reason == "too_long":
                await message.answer(t(lang, "messages", "error_codes_too_long"))
                return
            await message.answer(t(lang, "messages", "error_codes_empty"))
            return

        await state.update_data(order_codes=codes)
        await state.set_state(BotStates.confirm_order)
        await message.answer(
            t(lang, "messages", "codes_confirmation").format(codes=codes),
            reply_markup=confirm_order_keyboard(lang),
        )
    finally:
        await _set_processing(state, False)


@router.callback_query(F.data == "confirm_order_send")
async def confirm_order_send(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None:
        return
    if callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    entry = _user_entry(user_id)
    state_data = await state.get_data()
    codes = str(state_data.get("order_codes", "")).strip()

    if CHANNEL_ID is None:
        await callback.answer()
        return

    if not bool(entry.get("form_completed", False)):
        await state.clear()
        await callback.message.answer(
            t(lang, "messages", "form_required"),
            reply_markup=required_form_keyboard(lang),
        )
        await callback.answer()
        return

    delivery_method_channel = _delivery_method_for_channel(
        _resolve_delivery_method_key(str(entry.get("delivery_method_key", "")) or str(entry.get("delivery_method", "")))
    )

    text = t("en", "messages", "channel_template").format(
        language=html.escape(str(lang)),
        name=html.escape(str(entry.get("name", ""))),
        telegram=html.escape(str(entry.get("telegram", ""))),
        phone=html.escape(str(entry.get("phone", ""))),
        email=html.escape(str(entry.get("email", ""))),
        delivery_method=html.escape(delivery_method_channel),
        address=html.escape(str(entry.get("address", "-"))),
        locker_address=html.escape(str(entry.get("locker_address", "-"))),
        first_name=html.escape(str(entry.get("first_name", "-"))),
        last_name=html.escape(str(entry.get("last_name", "-"))),
        codes_block=f"<pre>{html.escape(codes)}</pre>",
        user_id=html.escape(str(user_id)),
    )

    await callback.bot.send_message(chat_id=CHANNEL_ID, text=text, parse_mode="HTML")

    entry["last_order_time"] = time.time()

    await state.clear()
    await callback.message.answer(t(lang, "messages", "order_sent"))
    await _show_main_menu(callback.message, user_id, lang)
    await callback.answer()
