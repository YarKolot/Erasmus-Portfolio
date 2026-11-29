from __future__ import annotations

import json
from typing import Any

import mysql.connector
from mysql.connector.connection import MySQLConnection
from mysql.connector.errors import Error

from settings import get_database_settings


def get_connection() -> MySQLConnection:
    db_settings = get_database_settings()
    return mysql.connector.connect(
        host=db_settings.get("host", "localhost"),
        port=int(db_settings.get("port", 3306)),
        user=db_settings.get("user", "root"),
        password=db_settings.get("password", ""),
        database=db_settings.get("database", "cz_v1"),
    )


def init_schema() -> None:
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("SHOW TABLES LIKE 'users'")
        users_exists = cursor.fetchone() is not None
        if users_exists:
            cursor.execute("SHOW COLUMNS FROM users LIKE 'user_id'")
            has_user_id = cursor.fetchone() is not None
            if not has_user_id:
                cursor.execute("DROP TABLE users")

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id BIGINT PRIMARY KEY,
                username VARCHAR(64) NOT NULL DEFAULT '',
                name VARCHAR(80) NOT NULL DEFAULT '',
                telegram VARCHAR(64) NOT NULL DEFAULT '',
                language_code VARCHAR(5) NOT NULL DEFAULT 'en',
                form_data LONGTEXT NOT NULL,
                active_promocodes LONGTEXT NOT NULL,
                used_promocodes LONGTEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS promocodes (
                id BIGINT PRIMARY KEY AUTO_INCREMENT,
                code VARCHAR(64) NOT NULL UNIQUE,
                discount DECIMAL(10,2) NOT NULL,
                type ENUM('percent', 'fixed') NOT NULL,
                max_uses INT NOT NULL DEFAULT 1,
                used_count INT NOT NULL DEFAULT 0,
                active TINYINT(1) NOT NULL DEFAULT 1,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()


def _json_load(value: Any, default: Any) -> Any:
    text = str(value or "").strip()
    if not text:
        return default
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return default
    return parsed


def _json_dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _default_form_data() -> dict[str, Any]:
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
    }


def get_user_data(user_id: int) -> dict[str, Any]:
    default_payload = {
        "user_id": int(user_id),
        "username": "",
        "name": "",
        "telegram": "",
        "language_code": "en",
        "form_data": _default_form_data(),
        "active_promocodes": [],
        "used_promocodes": [],
    }

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT user_id, username, name, telegram, language_code, form_data, active_promocodes, used_promocodes
            FROM users WHERE user_id = %s LIMIT 1
            """,
            (int(user_id),),
        )
        row = cursor.fetchone()
        if not row:
            return default_payload

        return {
            "user_id": int(row.get("user_id") or user_id),
            "username": str(row.get("username") or ""),
            "name": str(row.get("name") or ""),
            "telegram": str(row.get("telegram") or ""),
            "language_code": str(row.get("language_code") or "en") or "en",
            "form_data": _json_load(row.get("form_data"), _default_form_data()),
            "active_promocodes": _json_load(row.get("active_promocodes"), []),
            "used_promocodes": _json_load(row.get("used_promocodes"), []),
        }
    except Error:
        return default_payload
    finally:
        cursor.close()
        connection.close()


def save_user_data(
    *,
    user_id: int,
    username: str,
    language_code: str,
    name: str,
    telegram: str,
    form_data: dict[str, Any],
    active_promocodes: list[dict[str, Any]],
    used_promocodes: list[dict[str, Any]],
) -> None:
    sql = """
        INSERT INTO users (user_id, username, name, telegram, language_code, form_data, active_promocodes, used_promocodes)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            username = VALUES(username),
            name = VALUES(name),
            telegram = VALUES(telegram),
            language_code = VALUES(language_code),
            form_data = VALUES(form_data),
            active_promocodes = VALUES(active_promocodes),
            used_promocodes = VALUES(used_promocodes)
    """

    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            sql,
            (
                int(user_id),
                str(username or "")[:64],
                str(name or "")[:80],
                str(telegram or "")[:64],
                str(language_code or "en")[:5],
                _json_dump(form_data or _default_form_data()),
                _json_dump(active_promocodes or []),
                _json_dump(used_promocodes or []),
            ),
        )
        connection.commit()
    except Error:
        connection.rollback()
    finally:
        cursor.close()
        connection.close()


def clear_user_runtime_data(user_id: int) -> None:
    data = get_user_data(user_id)
    save_user_data(
        user_id=int(user_id),
        username=str(data.get("username") or ""),
        language_code=str(data.get("language_code") or "en"),
        name="",
        telegram="",
        form_data=_default_form_data(),
        active_promocodes=[],
        used_promocodes=[],
    )


def list_active_promocodes(user_id: int) -> list[dict[str, Any]]:
    data = get_user_data(user_id)
    promos = data.get("active_promocodes")
    return promos if isinstance(promos, list) else []


def pop_active_promocodes(user_id: int) -> list[dict[str, Any]]:
    data = get_user_data(user_id)
    active_promos = data.get("active_promocodes")
    if not isinstance(active_promos, list):
        active_promos = []

    save_user_data(
        user_id=int(user_id),
        username=str(data.get("username") or ""),
        language_code=str(data.get("language_code") or "en"),
        name=str(data.get("name") or ""),
        telegram=str(data.get("telegram") or ""),
        form_data=data.get("form_data") if isinstance(data.get("form_data"), dict) else _default_form_data(),
        active_promocodes=[],
        used_promocodes=data.get("used_promocodes") if isinstance(data.get("used_promocodes"), list) else [],
    )
    return active_promos


def activate_promocode(user_id: int, code: str) -> tuple[bool, str, dict[str, Any] | None]:
    normalized_code = str(code or "").strip().upper()
    if not normalized_code:
        return False, "not_found", None

    try:
        connection = get_connection()
    except Error:
        return False, "not_found", None

    cursor = connection.cursor(dictionary=True)
    try:
        connection.start_transaction()

        cursor.execute(
            "SELECT id, code, discount, type, max_uses, used_count, active FROM promocodes WHERE UPPER(code) = %s LIMIT 1 FOR UPDATE",
            (normalized_code,),
        )
        promo_row = cursor.fetchone()
        if not promo_row:
            connection.rollback()
            return False, "not_found", None

        is_active = int(promo_row.get("active") or 0) == 1
        used_count = int(promo_row.get("used_count") or 0)
        max_uses = int(promo_row.get("max_uses") or 0)
        if not is_active or (max_uses > 0 and used_count >= max_uses):
            connection.rollback()
            return False, "not_found", None

        cursor.execute(
            "SELECT user_id, username, name, telegram, language_code, form_data, active_promocodes, used_promocodes FROM users WHERE user_id = %s LIMIT 1 FOR UPDATE",
            (int(user_id),),
        )
        user_row = cursor.fetchone()
        if user_row:
            active_promos = _json_load(user_row.get("active_promocodes"), [])
            used_promos = _json_load(user_row.get("used_promocodes"), [])
            username = str(user_row.get("username") or "")
            language_code = str(user_row.get("language_code") or "en") or "en"
            name = str(user_row.get("name") or "")
            telegram = str(user_row.get("telegram") or "")
            form_data = _json_load(user_row.get("form_data"), _default_form_data())
        else:
            active_promos = []
            used_promos = []
            username = ""
            language_code = "en"
            name = ""
            telegram = ""
            form_data = _default_form_data()

        activated_codes = {str(item.get("code") or "").upper() for item in active_promos if isinstance(item, dict)}
        used_codes = {str(item.get("code") or "").upper() for item in used_promos if isinstance(item, dict)}
        if normalized_code in activated_codes or normalized_code in used_codes:
            connection.rollback()
            return False, "already_activated", None

        promo_payload = {
            "id": int(promo_row.get("id") or 0),
            "code": str(promo_row.get("code") or normalized_code),
            "discount": float(promo_row.get("discount") or 0),
            "type": str(promo_row.get("type") or "fixed"),
        }
        active_promos.append(promo_payload)
        used_promos.append(promo_payload)

        if user_row:
            cursor.execute(
                """
                UPDATE users
                SET active_promocodes = %s,
                    used_promocodes = %s,
                    username = %s,
                    language_code = %s,
                    name = %s,
                    telegram = %s,
                    form_data = %s
                WHERE user_id = %s
                """,
                (
                    _json_dump(active_promos),
                    _json_dump(used_promos),
                    username,
                    language_code,
                    name,
                    telegram,
                    _json_dump(form_data),
                    int(user_id),
                ),
            )
        else:
            cursor.execute(
                """
                INSERT INTO users (user_id, username, name, telegram, language_code, form_data, active_promocodes, used_promocodes)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    int(user_id),
                    username,
                    name,
                    telegram,
                    language_code,
                    _json_dump(form_data),
                    _json_dump(active_promos),
                    _json_dump(used_promos),
                ),
            )

        next_used_count = used_count + 1
        next_active = 1
        if max_uses > 0 and next_used_count >= max_uses:
            next_active = 0

        cursor.execute(
            "UPDATE promocodes SET used_count = %s, active = %s WHERE id = %s",
            (next_used_count, next_active, int(promo_row.get("id") or 0)),
        )

        connection.commit()
        return True, "activated", promo_payload
    except Error:
        connection.rollback()
        return False, "not_found", None
    finally:
        cursor.close()
        connection.close()


def get_product_names_by_sku(skus: list[str], language_code: str = "en") -> dict[str, str]:
    cleaned = [str(s).strip() for s in skus if str(s).strip()]
    if not cleaned:
        return {}

    placeholders = ", ".join(["%s"] * len(cleaned))
    sql = f"""
        SELECT p.sku,
               COALESCE(pt_req.name, pt_en.name, p.sku) AS product_name
        FROM products p
        LEFT JOIN product_translations pt_req
            ON pt_req.product_id = p.id AND pt_req.language_code = %s
        LEFT JOIN product_translations pt_en
            ON pt_en.product_id = p.id AND pt_en.language_code = 'en'
        WHERE p.sku IN ({placeholders})
    """

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(sql, [language_code, *cleaned])
        rows = cursor.fetchall() or []
        return {str(row.get("sku") or ""): str(row.get("product_name") or "") for row in rows}
    except Error:
        return {sku: sku for sku in cleaned}
    finally:
        cursor.close()
        connection.close()


def validate_product_skus(skus: list[str]) -> tuple[bool, list[str]]:
    """Validate that all SKUs exist in the database.
    
    Returns:
        (all_valid, invalid_skus) - True if all exist, list of invalid SKU codes
    """
    cleaned = [str(s).strip() for s in skus if str(s).strip()]
    if not cleaned:
        return True, []

    placeholders = ", ".join(["%s"] * len(cleaned))
    sql = f"SELECT sku FROM products WHERE sku IN ({placeholders})"

    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(sql, cleaned)
        rows = cursor.fetchall() or []
        found_skus = {row[0] for row in rows}
        invalid = [sku for sku in cleaned if sku not in found_skus]
        return len(invalid) == 0, invalid
    except Error:
        return True, []
    finally:
        cursor.close()
        connection.close()


def upsert_user(telegram_id: int, username: str = "", language: str = "en") -> int:
    try:
        data = get_user_data(int(telegram_id))
        save_user_data(
            user_id=int(telegram_id),
            username=str(username or "")[:64],
            language_code=str(language or "en")[:5],
            name=str(data.get("name") or ""),
            telegram=str(data.get("telegram") or ""),
            form_data=data.get("form_data") if isinstance(data.get("form_data"), dict) else _default_form_data(),
            active_promocodes=data.get("active_promocodes") if isinstance(data.get("active_promocodes"), list) else [],
            used_promocodes=data.get("used_promocodes") if isinstance(data.get("used_promocodes"), list) else [],
        )
    except Error:
        return 0
    return 1


def get_user_language(telegram_id: int) -> str | None:
    sql = "SELECT language_code FROM users WHERE user_id = %s LIMIT 1"

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(sql, (int(telegram_id),))
        row = cursor.fetchone()
        if not row:
            return None
        value = str(row.get("language_code") or "").strip().lower()
        return value or None
    except Error:
        return None
    finally:
        cursor.close()
        connection.close()
