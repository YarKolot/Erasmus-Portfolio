import re

from localization import cfg_int


TELEGRAM_CHARS_RE = re.compile(r"^[A-Za-z0-9_]+$")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def validate_name(value: str) -> bool:
    cleaned = value.strip()
    if not cleaned or len(cleaned) > 80:
        return False
    return all(ch.isprintable() for ch in cleaned)


def validate_phone(value: str) -> bool:
    cleaned = value.strip()
    if not cleaned.startswith("+"):
        return False
    if not cleaned[1:].isdigit():
        return False

    min_len = cfg_int("phone_min_length")
    max_len = cfg_int("phone_max_length")
    return min_len <= len(cleaned) <= max_len


def validate_email(value: str) -> bool:
    cleaned = value.strip()
    max_len = cfg_int("email_max_length")
    return bool(cleaned) and len(cleaned) <= max_len and bool(EMAIL_RE.fullmatch(cleaned))


def validate_telegram(value: str) -> bool:
    cleaned = value.strip()
    if not cleaned.startswith("@"):
        return False

    username = cleaned[1:]
    min_len = cfg_int("min_tg_length")
    return min_len <= len(username) <= 32 and bool(TELEGRAM_CHARS_RE.fullmatch(username))


def validate_order_codes(value: str) -> tuple[bool, str | None]:
    cleaned = value.strip()
    if not cleaned:
        return False, "empty"
    if len(cleaned) > cfg_int("max_order_codes_length"):
        return False, "too_long"
    return True, None


def parse_order_code_lines(value: str) -> tuple[list[tuple[int, str, str]], str | None]:
    lines = [line.strip() for line in str(value or "").splitlines() if line.strip()]
    parsed: list[tuple[int, str, str]] = []
    for raw_line in lines:
        match = re.fullmatch(r"(\d{2})([A-Za-z0-9_-]{2,64})", raw_line)
        if not match:
            return [], "format"
        qty = int(match.group(1))
        sku = match.group(2)
        if qty <= 0:
            return [], "format"
        parsed.append((qty, sku, raw_line))
    return parsed, None


def normalize_plain_text(value: str, max_len: int = 180) -> str:
    cleaned = " ".join(value.strip().split())
    return cleaned[:max_len]


def validate_plain_text(value: str, max_len: int = 180) -> bool:
    cleaned = value.strip()
    if not cleaned:
        return False
    if len(cleaned) > max_len:
        return False
    return all(ch.isprintable() for ch in cleaned)
