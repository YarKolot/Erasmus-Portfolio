import json
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
SETTINGS_PATH = BASE_DIR / "settings.json"


def load_settings() -> dict[str, Any]:
    with SETTINGS_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


SETTINGS = load_settings()


def get_database_settings() -> dict[str, Any]:
    return dict(SETTINGS.get("database", {}))


def get_site_catalog_url() -> str:
    site = SETTINGS.get("site", {})
    return str(site.get("catalog_url", "http://127.0.0.1:5000/catalog")).strip()


def get_bot_username() -> str:
    return str(SETTINGS.get("bot_username", "")).strip()


def get_admin_ids() -> set[int]:
    raw_admin_ids = SETTINGS.get("admin_ids", [])
    admin_ids: set[int] = set()

    if isinstance(raw_admin_ids, list):
        for item in raw_admin_ids:
            try:
                admin_ids.add(int(item))
            except (TypeError, ValueError):
                continue

    return admin_ids


def get_bot_config() -> dict[str, Any]:
    return dict(SETTINGS.get("bot_config", {}))


def get_limits() -> dict[str, Any]:
    # Backward-compatible alias for old callers.
    return get_bot_config()
