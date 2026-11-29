import json
from pathlib import Path
from typing import Any

from settings import get_bot_config

LOCALES_PATH = Path(__file__).resolve().parent / "locales" / "locales.json"


def load_locales() -> dict[str, Any]:
    with LOCALES_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


LOCALES = load_locales()
CONFIG = get_bot_config()


def t(lang: str, section: str, key: str) -> str:
    language = lang if lang in LOCALES else "en"
    section_data = LOCALES.get(language, {}).get(section, {})
    fallback_data = LOCALES.get("en", {}).get(section, {})
    return section_data.get(key, fallback_data.get(key, key))


def cfg_int(key: str) -> int:
    value = CONFIG.get(key)
    if not isinstance(value, int):
        raise ValueError(f"Config key '{key}' must be int")
    return value


def cfg_str(key: str) -> str:
    value = CONFIG.get(key)
    if not isinstance(value, str):
        raise ValueError(f"Config key '{key}' must be str")
    return value
