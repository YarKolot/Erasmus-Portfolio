import time
import ipaddress
from typing import Any
from urllib.parse import urlparse

from aiogram import F, Router
from aiogram.exceptions import TelegramNetworkError
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from db import (
    activate_promocode,
    clear_user_runtime_data,
    get_product_names_by_sku,
    get_user_data,
    get_user_language,
    list_active_promocodes,
    pop_active_promocodes,
    save_user_data,
    upsert_user,
    validate_product_skus,
)
from keyboards import (
    apply_promocodes_keyboard,
    confirm_form_keyboard,
    delivery_method_keyboard,
    instruction_keyboard,
    language_keyboard,
    main_menu_keyboard,
    promocode_menu_keyboard,
    required_form_keyboard,
    saved_data_decision_keyboard,
)
from localization import cfg_int, cfg_str, t
from settings import get_site_catalog_url, get_support_url
from states import BotStates
from validation import (
    normalize_plain_text,
    parse_order_code_lines,
    validate_email,
    validate_name,
    validate_order_codes,
    validate_phone,
    validate_plain_text,
)

router = Router()
admin_router = Router()

# Strictly process user interaction only in private chats.
router.message.filter(F.chat.type == "private")
router.callback_query.filter(F.message.chat.type == "private")

user_languages: dict[int, str] = {}
user_data: dict[int, dict[str, str | bool | float]] = {}
CHANNEL_ID: int | None = None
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
    cached = user_languages.get(user_id)
    if cached in SUPPORTED_LANGS:
        return cached

    stored = get_user_language(user_id)
    if stored in SUPPORTED_LANGS:
        user_languages[user_id] = stored
        return stored

    user_languages[user_id] = "en"
    return "en"


def _resolve_telegram_username(user_id: int, username: str | None) -> str:
    normalized = str(username or "").strip().lstrip("@")
    if normalized:
        return f"@{normalized}"
    return f"id:{user_id}"


def _default_user_entry() -> dict[str, str | bool | float]:
    return {
        "form_completed": False,
        "name": "",
        "telegram": "",
        "phone": "-",
        "email": "-",
        "delivery_method_key": "",
        "delivery_method": "-",
        "address": "-",
        "locker_address": "-",
        "first_name": "-",
        "last_name": "-",
        "active_promocodes": [],
        "used_promocodes": [],
        "last_order_time": 0.0,
    }


def _user_entry(user_id: int) -> dict[str, str | bool | float]:
    if user_id not in user_data:
        db_data = get_user_data(user_id)
        form_data = db_data.get("form_data") if isinstance(db_data.get("form_data"), dict) else {}
        entry = _default_user_entry()
        entry["form_completed"] = bool(form_data.get("form_completed", False))
        entry["name"] = str(form_data.get("name", "") or "")
        entry["telegram"] = str(form_data.get("telegram", "") or "")
        entry["phone"] = str(form_data.get("phone", "-") or "-")
        entry["email"] = str(form_data.get("email", "-") or "-")
        entry["delivery_method_key"] = str(form_data.get("delivery_method_key", "") or "")
        entry["delivery_method"] = str(form_data.get("delivery_method", "-") or "-")
        entry["address"] = str(form_data.get("address", "-") or "-")
        entry["locker_address"] = str(form_data.get("locker_address", "-") or "-")
        entry["first_name"] = str(form_data.get("first_name", "-") or "-")
        entry["last_name"] = str(form_data.get("last_name", "-") or "-")
        entry["active_promocodes"] = db_data.get("active_promocodes") if isinstance(db_data.get("active_promocodes"), list) else []
        entry["used_promocodes"] = db_data.get("used_promocodes") if isinstance(db_data.get("used_promocodes"), list) else []
        entry["last_order_time"] = float(form_data.get("last_order_time", 0.0) or 0.0)
        user_data[user_id] = entry
    return user_data[user_id]


def _persist_user_entry(user_id: int) -> None:
    entry = _user_entry(user_id)
    db_data = get_user_data(user_id)
    form_data = {
        "form_completed": bool(entry.get("form_completed", False)),
        "name": str(entry.get("name", "") or ""),
        "telegram": str(entry.get("telegram", "") or ""),
        "phone": str(entry.get("phone", "-") or "-"),
        "email": str(entry.get("email", "-") or "-"),
        "delivery_method_key": str(entry.get("delivery_method_key", "") or ""),
        "delivery_method": str(entry.get("delivery_method", "-") or "-"),
        "address": str(entry.get("address", "-") or "-"),
        "locker_address": str(entry.get("locker_address", "-") or "-"),
        "first_name": str(entry.get("first_name", "-") or "-"),
        "last_name": str(entry.get("last_name", "-") or "-"),
        "last_order_time": float(entry.get("last_order_time", 0.0) or 0.0),
    }
    save_user_data(
        user_id=user_id,
        username=str(db_data.get("username") or ""),
        language_code=_user_language(user_id),
        name=str(entry.get("name", "") or ""),
        telegram=str(entry.get("telegram", "") or ""),
        form_data=form_data,
        active_promocodes=entry.get("active_promocodes") if isinstance(entry.get("active_promocodes"), list) else [],
        used_promocodes=entry.get("used_promocodes") if isinstance(entry.get("used_promocodes"), list) else [],
    )


def _is_filled(value: str | bool | float | None) -> bool:
    text = str(value or "").strip()
    return bool(text and text != "-")


def _resolve_delivery_method_key(value: str) -> str:
    normalized = str(value or "").strip()
    if normalized in {"delivery_pickup", "delivery_home", "delivery_inpost"}:
        return normalized
    return ""


def _delivery_method_localized(lang: str, method_key: str) -> str:
    if method_key in {"delivery_pickup", "delivery_home", "delivery_inpost"}:
        return t(lang, "buttons", method_key)
    return "-"


def _delivery_method_for_channel(method_key: str) -> str:
    if method_key == "delivery_pickup":
        return "Самовывоз"
    if method_key == "delivery_home":
        return "Домашняя доставка"
    if method_key == "delivery_inpost":
        return "Пачкомат InPost"
    return "-"


def _format_promocode_value(promo: dict[str, Any]) -> str:
    promo_type = str(promo.get("type") or "fixed")
    discount_value = float(promo.get("discount") or 0)
    if promo_type == "percent":
        return f"{discount_value:g}%"
    return f"-{discount_value:g} PLN" if discount_value != 0 else "0 PLN"


def _build_promocode_menu_text(lang: str, promos: list[dict[str, Any]]) -> str:
    if not promos:
        return t(lang, "messages", "promocode_menu_empty")

    percent_total = 0.0
    fixed_total = 0.0
    promo_lines: list[str] = []
    for promo in promos:
        if not isinstance(promo, dict):
            continue
        code = _md_escape(str(promo.get("code") or ""))
        promo_type = str(promo.get("type") or "fixed")
        value = float(promo.get("discount") or 0)
        if promo_type == "percent":
            percent_total += value
        else:
            fixed_total += value
        promo_lines.append(f"- {code}: {_format_promocode_value(promo)}")

    if not promo_lines:
        return t(lang, "messages", "promocode_menu_empty")

    return t(lang, "messages", "promocode_menu_with_totals").format(
        codes="\n".join(promo_lines),
        total_percent=f"{percent_total:g}%",
        total_fixed=f"-{fixed_total:g} PLN" if fixed_total != 0 else "0 PLN",
    )


def _md_escape(value: str) -> str:
    text = str(value or "")
    for ch in ["\\", "*", "_", "`", "["]:
        text = text.replace(ch, f"\\{ch}")
    return text


def _build_summary_lines(lang: str, entry: dict[str, str | bool | float]) -> list[str]:
    lines: list[str] = []
    pairs = [
        ("label_name", str(entry.get("name", "")).strip()),
        ("label_telegram", str(entry.get("telegram", "")).strip()),
        ("label_phone", str(entry.get("phone", "")).strip()),
        ("label_email", str(entry.get("email", "")).strip()),
        ("label_delivery_method", _delivery_method_localized(lang, str(entry.get("delivery_method_key", "")))),
        ("label_address", str(entry.get("address", "")).strip()),
        ("label_locker_address", str(entry.get("locker_address", "")).strip()),
        ("label_first_name", str(entry.get("first_name", "")).strip()),
        ("label_last_name", str(entry.get("last_name", "")).strip()),
    ]

    for label_key, value in pairs:
        if _is_filled(value):
            lines.append(f"*{_md_escape(t(lang, 'messages', label_key))}:* {_md_escape(value)}")
    return lines


def _build_catalog_url() -> tuple[str | None, str]:
    base_url = get_site_catalog_url().strip()
    if not base_url:
        return None, ""

    parsed = urlparse(base_url)
    scheme = parsed.scheme.lower()
    host = (parsed.hostname or "").strip().lower()

    # Telegram inline URL buttons require a public HTTP(S) URL.
    if scheme not in {"http", "https"} or not host:
        return None, ""
    if host == "localhost" or host.endswith(".local"):
        return None, ""

    try:
        ip_addr = ipaddress.ip_address(host)
        if (
            ip_addr.is_private
            or ip_addr.is_loopback
            or ip_addr.is_link_local
            or ip_addr.is_reserved
            or ip_addr.is_multicast
            or ip_addr.is_unspecified
        ):
            return None, ""
    except ValueError:
        # For hostnames (not IP), ensure the host looks public enough for Telegram.
        if "." not in host:
            return None, ""

    return base_url, base_url


async def _show_main_menu(message: Message, user_id: int, lang: str) -> None:
    completed = bool(_user_entry(user_id).get("form_completed", False))
    catalog_button_url, _ = _build_catalog_url()
    tg_channel_url = ""
    try:
        tg_channel_url = cfg_str("tg_channel_url").strip()
    except ValueError:
        tg_channel_url = ""

    await message.answer(
        t(lang, "messages", "main_menu"),
        reply_markup=main_menu_keyboard(lang, completed, catalog_button_url, tg_channel_url or None),
    )


async def _reset_form_data(state: FSMContext, target: str) -> None:
    await state.clear()
    await state.update_data(form_target=target)


async def _start_form_flow(message: Message, state: FSMContext, lang: str, target: str) -> None:
    await _reset_form_data(state, target)
    await state.set_state(BotStates.waiting_for_name)
    await message.answer(t(lang, "messages", "ask_name"))


async def _ask_apply_promocodes_or_codes(message: Message, state: FSMContext, user_id: int, lang: str) -> None:
    if await _is_order_cooldown_active(message, user_id, lang):
        return

    active_promos = list_active_promocodes(user_id)
    entry = _user_entry(user_id)
    entry["active_promocodes"] = active_promos
    _persist_user_entry(user_id)

    await state.update_data(apply_active_promocodes=False)
    if active_promos:
        promo_codes = ", ".join(_md_escape(str(item.get("code") or "")) for item in active_promos if isinstance(item, dict))
        await message.answer(
            t(lang, "messages", "ask_apply_promocodes").format(codes=promo_codes),
            reply_markup=apply_promocodes_keyboard(lang),
        )
    else:
        await state.set_state(BotStates.waiting_for_codes)
        await message.answer(t(lang, "messages", "ask_order_codes"))


async def _is_order_cooldown_active(message: Message, user_id: int, lang: str) -> bool:
    entry = _user_entry(user_id)
    cooldown = max(0, int(cfg_int("order_cooldown_seconds")))
    now = time.time()
    delta = now - float(entry.get("last_order_time", 0.0) or 0.0)
    if delta < cooldown:
        await message.answer(t(lang, "messages", "cooldown_active").format(seconds=int(cooldown - delta)))
        await _show_main_menu(message, user_id, lang)
        return True
    return False


async def _submit_order_codes(
    message: Message,
    user_id: int,
    lang: str,
    codes_text: str,
    apply_active_promocodes: bool,
) -> str:
    if CHANNEL_ID is None:
        await message.answer(t(lang, "messages", "error_loading"))
        return "retry"

    if await _is_order_cooldown_active(message, user_id, lang):
        return "menu"

    entry = _user_entry(user_id)
    now = time.time()

    ok, error_key = validate_order_codes(codes_text)
    if not ok:
        if error_key == "empty":
            await message.answer(t(lang, "messages", "error_codes_empty"))
            return "retry"
        if error_key == "too_long":
            await message.answer(t(lang, "messages", "error_codes_too_long"))
            return "retry"

    parsed, parse_error = parse_order_code_lines(codes_text)
    if parse_error:
        await message.answer(t(lang, "messages", "error_codes_format"))
        return "retry"

    unique_skus = sorted({sku for _, sku, _ in parsed})
    sku_to_raw_lines: dict[str, list[str]] = {}
    for _, sku, raw in parsed:
        sku_to_raw_lines.setdefault(sku, []).append(raw)

    all_valid, invalid_skus = validate_product_skus(unique_skus)
    if not all_valid:
        invalid_lines: list[str] = []
        for sku in invalid_skus:
            invalid_lines.extend(sku_to_raw_lines.get(sku, [sku]))

        await message.answer(
            t(lang, "messages", "error_codes_invalid_detailed").format(codes="\n".join(invalid_lines))
        )
        await _show_main_menu(message, user_id, lang)
        return "menu"

    sku_to_name = get_product_names_by_sku(unique_skus, language_code="ru")

    decoded_lines: list[str] = []
    raw_lines: list[str] = []
    for qty, sku, raw in parsed:
        raw_lines.append(raw)
        name = sku_to_name.get(sku, sku)
        decoded_lines.append(f"x{qty} | {name} | {sku}")

    applied_promos: list[dict[str, str | float]]
    if apply_active_promocodes:
        applied_promos = pop_active_promocodes(user_id)
    else:
        applied_promos = []

    entry["active_promocodes"] = list_active_promocodes(user_id)
    _persist_user_entry(user_id)

    promo_lines: list[str] = []
    percent_total = 0.0
    fixed_total = 0.0
    for promo in applied_promos:
        code = str(promo.get("code") or "")
        promo_type = str(promo.get("type") or "fixed")
        discount_value = float(promo.get("discount") or 0)
        if promo_type == "percent":
            percent_total += discount_value
            promo_lines.append(f"- {code}: -{discount_value:g}%")
        else:
            fixed_total += discount_value
            promo_lines.append(f"- {code}: -{discount_value:g} PLN")

    if promo_lines:
        total_parts: list[str] = []
        if percent_total > 0:
            total_parts.append(f"{percent_total:g}%")
        if fixed_total > 0:
            total_parts.append(f"-{fixed_total:g} PLN")
        discount_total_text = " + ".join(total_parts) if total_parts else "0"
        promo_block = (
            "Примененные промокоды:\n"
            f"{chr(10).join(promo_lines)}\n"
            f"Суммарная скидка: {discount_total_text}"
        )
    else:
        promo_block = "Примененные промокоды:\n- нет"

    channel_message = (
        f"Имя: {entry.get('name', '-') or '-'}\n"
        f"Телеграм: {entry.get('telegram', '-') or '-'}\n"
        f"Телефон: {entry.get('phone', '-') or '-'}\n"
        f"Email: {entry.get('email', '-') or '-'}\n"
        f"Метод доставки: {_delivery_method_for_channel(str(entry.get('delivery_method_key', '')))}\n"
        f"Адрес: {entry.get('address', '-') or '-'}\n"
        f"Адрес пачкомата: {entry.get('locker_address', '-') or '-'}\n"
        f"Имя получателя: {entry.get('first_name', '-') or '-'}\n"
        f"Фамилия получателя: {entry.get('last_name', '-') or '-'}\n"
        f"User ID: {user_id}\n"
        "\n"
        f"{promo_block}\n"
        "\n"
        "Расшифрованные коды:\n"
        f"{chr(10).join(decoded_lines)}\n"
        "\n"
        "Оригинальные коды:\n"
        f"{chr(10).join(raw_lines)}"
    )

    await message.bot.send_message(CHANNEL_ID, channel_message, parse_mode=None)
    entry["last_order_time"] = now
    _persist_user_entry(user_id)
    await message.answer(t(lang, "messages", "order_sent"))
    await _show_main_menu(message, user_id, lang)
    return "ok"


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    if message.from_user is None:
        return

    user_id = message.from_user.id
    username = str(message.from_user.username or "")
    stored_lang = get_user_language(user_id)
    lang = stored_lang if stored_lang in SUPPORTED_LANGS else _user_language(user_id)
    if lang not in SUPPORTED_LANGS:
        lang = "en"

    user_languages[user_id] = lang
    upsert_user(user_id, username=username, language=lang)
    _user_entry(user_id)

    if stored_lang in SUPPORTED_LANGS:
        await message.answer(t(lang, "messages", "welcome"), parse_mode="Markdown")
        await _show_main_menu(message, user_id, lang)
        return

    await message.answer(t("ru", "messages", "select_language"), reply_markup=language_keyboard("ru"))


@router.message(Command("chatid"))
async def get_chat_id(message: Message) -> None:
    if message.from_user is None:
        return
    lang = _user_language(message.from_user.id)
    await message.answer(t(lang, "messages", "chat_id").format(chat_id=message.chat.id))


@admin_router.message(Command(commands=["stop", "shutdown"], ignore_case=True))
async def stop_bot(message: Message) -> None:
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

    user_data.clear()
    user_languages.clear()

    if DISPATCHER is not None:
        await DISPATCHER.stop_polling()


@router.callback_query(F.data.startswith("lang_"))
async def choose_language(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    await state.clear()
    language = callback.data.split("_", maxsplit=1)[1]
    if language not in SUPPORTED_LANGS:
        language = "en"

    user_id = callback.from_user.id
    username = str(callback.from_user.username or "")
    user_languages[user_id] = language
    _user_entry(user_id)
    upsert_user(user_id, username=username, language=language)

    await callback.message.answer(t(language, "messages", "welcome"), parse_mode="Markdown")
    await _show_main_menu(callback.message, user_id, language)
    await callback.answer()


@router.callback_query(F.data == "open_menu")
async def open_menu(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    await state.clear()
    user_id = callback.from_user.id
    lang = _user_language(user_id)
    await _show_main_menu(callback.message, user_id, lang)
    await callback.answer()


@router.callback_query(F.data == "catalog_unavailable")
async def catalog_unavailable(callback: CallbackQuery) -> None:
    if callback.from_user is None or callback.message is None:
        return

    lang = _user_language(callback.from_user.id)
    base_url = get_site_catalog_url().strip()
    if base_url:
        await callback.message.answer(
            f"{t(lang, 'messages', 'catalog_url_not_supported')}\n\n{base_url}"
        )
    else:
        await callback.message.answer(t(lang, "messages", "catalog_url_not_supported"))
    await callback.answer()


@router.callback_query(F.data == "instruction")
async def show_instruction(callback: CallbackQuery) -> None:
    if callback.from_user is None or callback.message is None:
        return

    lang = _user_language(callback.from_user.id)
    support_url = get_support_url().strip() or None
    await callback.message.answer(
        t(lang, "messages", "instruction"),
        reply_markup=instruction_keyboard(lang, support_url),
    )
    await callback.answer()


@router.callback_query(F.data == "support_unavailable")
async def support_unavailable(callback: CallbackQuery) -> None:
    if callback.from_user is None or callback.message is None:
        return

    lang = _user_language(callback.from_user.id)
    await callback.message.answer(t(lang, "messages", "support_unavailable"))
    await callback.answer()


@router.callback_query(F.data == "restart")
async def restart_flow(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    user_data[user_id] = _default_user_entry()
    clear_user_runtime_data(user_id)
    await state.clear()
    await callback.message.answer(t(lang, "messages", "select_language"), reply_markup=language_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data == "show_form")
async def show_form(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    await _start_form_flow(callback.message, state, lang, target="menu")
    await callback.answer()


@router.callback_query(F.data == "make_order")
async def make_order(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    entry = _user_entry(user_id)

    if not bool(entry.get("form_completed", False)):
        await callback.message.answer(
            t(lang, "messages", "form_required_before_order"),
            reply_markup=required_form_keyboard(lang),
        )
        await callback.answer()
        return

    if await _is_order_cooldown_active(callback.message, user_id, lang):
        await state.clear()
        await callback.answer()
        return

    await state.clear()
    summary_lines = _build_summary_lines(lang, entry)
    if summary_lines:
        await callback.message.answer(
            f"{t(lang, 'messages', 'ask_use_saved_data_with_summary')}\n\n" + "\n".join(summary_lines),
            reply_markup=saved_data_decision_keyboard(lang),
            parse_mode="Markdown",
        )
    else:
        await callback.message.answer(
            t(lang, "messages", "ask_use_saved_data"),
            reply_markup=saved_data_decision_keyboard(lang),
        )
    await callback.answer()


@router.callback_query(F.data == "start_fill_form")
async def start_fill_form(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    await _start_form_flow(callback.message, state, lang, target="menu")
    await callback.answer()


@router.callback_query(F.data == "use_saved_yes")
async def use_saved_yes(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)

    await state.clear()
    await _ask_apply_promocodes_or_codes(callback.message, state, user_id, lang)
    await callback.answer()


@router.callback_query(F.data == "use_saved_no")
async def use_saved_no(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    await callback.message.answer(t(lang, "messages", "refill_form_transition"))
    await _start_form_flow(callback.message, state, lang, target="order")
    await callback.answer()


@router.callback_query(F.data == "promocode_menu")
async def promocode_menu(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    active_promos = list_active_promocodes(user_id)
    entry = _user_entry(user_id)
    entry["active_promocodes"] = active_promos
    _persist_user_entry(user_id)

    text = _build_promocode_menu_text(lang, active_promos)

    await state.clear()
    await callback.message.answer(text, reply_markup=promocode_menu_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data == "promocode_activate")
async def promocode_activate(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    await state.set_state(BotStates.waiting_for_promocode)
    try:
        await callback.message.answer(t(lang, "messages", "ask_promocode_input"))
    except TelegramNetworkError:
        await callback.answer()
        return
    await callback.answer()


@router.callback_query(F.data == "apply_promos_yes")
async def apply_promos_yes(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    if await _is_order_cooldown_active(callback.message, user_id, lang):
        await state.clear()
        await callback.answer()
        return

    await state.update_data(apply_active_promocodes=True)
    await state.set_state(BotStates.waiting_for_codes)
    await callback.message.answer(t(lang, "messages", "ask_order_codes"))
    await callback.answer()


@router.callback_query(F.data == "apply_promos_no")
async def apply_promos_no(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    if await _is_order_cooldown_active(callback.message, user_id, lang):
        await state.clear()
        await callback.answer()
        return

    await state.update_data(apply_active_promocodes=False)
    await state.set_state(BotStates.waiting_for_codes)
    await callback.message.answer(t(lang, "messages", "ask_order_codes"))
    await callback.answer()


@router.callback_query(F.data.startswith("delivery_"))
async def choose_delivery_method(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    method_key = _resolve_delivery_method_key(callback.data)
    if not method_key:
        await callback.answer()
        return

    await state.update_data(form_delivery_method_key=method_key)

    if method_key == "delivery_pickup":
        await state.update_data(
            form_phone_number="-",
            form_email="-",
            form_first_name="-",
            form_last_name="-",
            form_delivery_address="-",
            form_inpost_address="-",
        )
        await _finish_form_summary(callback.message, state, lang)
        await callback.answer()
        return

    await state.set_state(BotStates.waiting_for_phone)
    await callback.message.answer(t(lang, "messages", "ask_contact_phone"))
    await callback.answer()


@router.callback_query(F.data == "confirm_form_yes")
async def confirm_form_yes(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    data = await state.get_data()
    entry = _user_entry(user_id)

    method_key = str(data.get("form_delivery_method_key", "")).strip()
    entry["name"] = str(data.get("form_display_name", "")).strip()
    entry["telegram"] = str(data.get("form_telegram_username", "")).strip()
    entry["phone"] = str(data.get("form_phone_number", "-")).strip() or "-"
    entry["email"] = str(data.get("form_email", "-")).strip() or "-"
    entry["delivery_method_key"] = method_key
    entry["delivery_method"] = _delivery_method_localized(lang, method_key)
    entry["first_name"] = str(data.get("form_first_name", "-")).strip() or "-"
    entry["last_name"] = str(data.get("form_last_name", "-")).strip() or "-"
    entry["address"] = str(data.get("form_delivery_address", "-")).strip() or "-"
    entry["locker_address"] = str(data.get("form_inpost_address", "-")).strip() or "-"
    entry["form_completed"] = True
    _persist_user_entry(user_id)

    target = str(data.get("form_target", "menu"))
    await state.clear()

    if target == "order":
        if await _is_order_cooldown_active(callback.message, user_id, lang):
            await state.clear()
            await callback.answer()
            return

        await callback.message.answer(t(lang, "messages", "form_success_order"))
        await _ask_apply_promocodes_or_codes(callback.message, state, user_id, lang)
        await callback.answer()
        return

    await callback.message.answer(t(lang, "messages", "form_success"))
    await _show_main_menu(callback.message, user_id, lang)
    await callback.answer()


@router.callback_query(F.data == "fill_form_again")
async def fill_form_again(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user is None or callback.message is None:
        return

    user_id = callback.from_user.id
    lang = _user_language(user_id)
    await callback.message.answer(t(lang, "messages", "refill_form_transition"))
    await _start_form_flow(callback.message, state, lang, target="menu")
    await callback.answer()


@router.message(BotStates.waiting_for_name)
async def process_name(message: Message, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return

    lang = _user_language(message.from_user.id)
    raw = normalize_plain_text(message.text, max_len=80)
    if not validate_name(raw):
        await message.answer(t(lang, "messages", "error_name_empty"))
        return

    await state.update_data(
        form_display_name=raw,
        form_telegram_username=_resolve_telegram_username(message.from_user.id, message.from_user.username),
    )
    await state.set_state(BotStates.waiting_for_delivery_method)
    await message.answer(t(lang, "messages", "ask_delivery_method"), reply_markup=delivery_method_keyboard(lang))


@router.message(BotStates.waiting_for_phone)
async def process_phone(message: Message, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return

    lang = _user_language(message.from_user.id)
    raw = message.text.strip()
    if not validate_phone(raw):
        await message.answer(t(lang, "messages", "error_phone"))
        return

    await state.update_data(form_phone_number=raw)
    await state.set_state(BotStates.waiting_for_email)
    await message.answer(t(lang, "messages", "ask_email"))


@router.message(BotStates.waiting_for_email)
async def process_email(message: Message, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return

    lang = _user_language(message.from_user.id)
    raw = message.text.strip()
    if not validate_email(raw):
        await message.answer(t(lang, "messages", "error_email"))
        return

    await state.update_data(form_email=raw)
    await state.set_state(BotStates.waiting_for_first_name)
    await message.answer(t(lang, "messages", "ask_delivery_first_name"))


@router.message(BotStates.waiting_for_first_name)
async def process_first_name(message: Message, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return

    lang = _user_language(message.from_user.id)
    raw = normalize_plain_text(message.text, max_len=80)
    if not validate_plain_text(raw, max_len=80):
        await message.answer(t(lang, "messages", "error_name_empty"))
        return

    await state.update_data(form_first_name=raw)
    await state.set_state(BotStates.waiting_for_last_name)
    await message.answer(t(lang, "messages", "ask_delivery_last_name"))


@router.message(BotStates.waiting_for_last_name)
async def process_last_name(message: Message, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return

    lang = _user_language(message.from_user.id)
    raw = normalize_plain_text(message.text, max_len=80)
    if not validate_plain_text(raw, max_len=80):
        await message.answer(t(lang, "messages", "error_name_empty"))
        return

    data = await state.get_data()
    method_key = _resolve_delivery_method_key(str(data.get("form_delivery_method_key", "")))
    await state.update_data(form_last_name=raw)

    if method_key == "delivery_home":
        await state.set_state(BotStates.waiting_for_address)
        await message.answer(t(lang, "messages", "ask_delivery_address"))
        return

    if method_key == "delivery_inpost":
        await state.set_state(BotStates.waiting_for_locker_address)
        await message.answer(t(lang, "messages", "ask_locker_address"))
        return

    await _finish_form_summary(message, state, lang)


@router.message(BotStates.waiting_for_address)
async def process_address(message: Message, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return

    lang = _user_language(message.from_user.id)
    raw = normalize_plain_text(message.text, max_len=180)
    if not validate_plain_text(raw, max_len=180):
        await message.answer(t(lang, "messages", "error_address_empty"))
        return

    await state.update_data(form_delivery_address=raw, form_inpost_address="-")
    await _finish_form_summary(message, state, lang)


@router.message(BotStates.waiting_for_locker_address)
async def process_locker_address(message: Message, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return

    lang = _user_language(message.from_user.id)
    raw = normalize_plain_text(message.text, max_len=180)
    if not validate_plain_text(raw, max_len=180):
        await message.answer(t(lang, "messages", "error_locker_empty"))
        return

    await state.update_data(form_inpost_address=raw, form_delivery_address="-")
    await _finish_form_summary(message, state, lang)


async def _finish_form_summary(message: Message, state: FSMContext, lang: str) -> None:
    data = await state.get_data()
    temp_entry: dict[str, str | bool | float] = {
        "name": str(data.get("form_display_name", "")).strip(),
        "telegram": str(data.get("form_telegram_username", "")).strip(),
        "phone": str(data.get("form_phone_number", "-")).strip() or "-",
        "email": str(data.get("form_email", "-")).strip() or "-",
        "delivery_method_key": str(data.get("form_delivery_method_key", "")).strip(),
        "address": str(data.get("form_delivery_address", "-")).strip() or "-",
        "locker_address": str(data.get("form_inpost_address", "-")).strip() or "-",
        "first_name": str(data.get("form_first_name", "-")).strip() or "-",
        "last_name": str(data.get("form_last_name", "-")).strip() or "-",
    }

    lines = _build_summary_lines(lang, temp_entry)
    await state.set_state(BotStates.confirm_form)
    if lines:
        await message.answer(
            f"{t(lang, 'messages', 'form_summary_title')}\n\n" + "\n".join(lines),
            parse_mode="Markdown",
        )
    else:
        await message.answer(t(lang, "messages", "form_summary_empty"))

    await message.answer(t(lang, "messages", "ask_form_confirmation"), reply_markup=confirm_form_keyboard(lang))


@router.message(BotStates.waiting_for_promocode)
async def process_promocode_input(message: Message, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return

    user_id = message.from_user.id
    lang = _user_language(user_id)
    raw_code = normalize_plain_text(message.text, max_len=64).upper()
    ok, status, promo = activate_promocode(user_id, raw_code)

    if not ok:
        if status == "already_activated":
            await message.answer(t(lang, "messages", "promocode_already_activated"))
        else:
            await message.answer(t(lang, "messages", "promocode_not_found"))
        await state.clear()
        promos = list_active_promocodes(user_id)
        await message.answer(_build_promocode_menu_text(lang, promos), reply_markup=promocode_menu_keyboard(lang))
        return

    entry = _user_entry(user_id)
    entry["active_promocodes"] = list_active_promocodes(user_id)
    _persist_user_entry(user_id)
    discount_value = float((promo or {}).get("discount") or 0)
    discount_type = str((promo or {}).get("type") or "fixed")
    if discount_type == "percent":
        discount_text = f"{discount_value:g}%"
    else:
        discount_text = f"-{discount_value:g} PLN" if discount_value != 0 else "0 PLN"

    await message.answer(
        t(lang, "messages", "promocode_activated").format(
            code=_md_escape(str((promo or {}).get("code") or raw_code),),
            discount=_md_escape(discount_text),
        )
    )
    await state.clear()
    promos = list_active_promocodes(user_id)
    await message.answer(_build_promocode_menu_text(lang, promos), reply_markup=promocode_menu_keyboard(lang))


@router.message(BotStates.waiting_for_codes)
async def process_order_codes(message: Message, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return

    user_id = message.from_user.id
    lang = _user_language(user_id)
    state_data = await state.get_data()
    apply_active_promocodes = bool(state_data.get("apply_active_promocodes", False))
    status = await _submit_order_codes(message, user_id, lang, message.text, apply_active_promocodes)
    if status in {"ok", "menu"}:
        await state.clear()


@router.message(F.text)
async def fallback_text(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    await state.clear()
    user_id = message.from_user.id
    lang = _user_language(user_id)
    await _show_main_menu(message, user_id, lang)
