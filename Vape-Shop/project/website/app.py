import os
import re
import secrets
import json
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, make_response, request, send_from_directory
import mysql.connector
from mysql.connector.connection import MySQLConnection

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent.parent
IMAGES_DIR = BASE_DIR / "data" / "images"
SETTINGS_PATH = REPO_ROOT / "project" / "settings.json"

app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


# In-memory order placeholder for future extension.
ORDERS_BUFFER: list[dict[str, Any]] = []
SUPPORTED_LANGS = {"en", "ru", "ua", "pl"}
SKU_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
CATEGORY_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
CSRF_COOKIE_NAME = "cz_csrf"


def load_settings() -> dict[str, Any]:
    with SETTINGS_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


SETTINGS = load_settings()


def _as_bool(value: Any, default: bool = True) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"1", "true", "yes", "on"}:
            return True
        if normalized in {"0", "false", "no", "off"}:
            return False
    return default


def get_public_config() -> dict[str, Any]:
    site = SETTINGS.get("site", {}) if isinstance(SETTINGS.get("site"), dict) else {}
    bot_username = str(SETTINGS.get("bot_username", "")).strip().lstrip("@")
    raw_tg_url = str(site.get("tg_bot_url", "")).strip()
    catalog_hover_blur_enabled = _as_bool(site.get("catalog_hover_blur_enabled", True), default=True)

    if raw_tg_url.startswith(("http://", "https://")):
        tg_bot_url = raw_tg_url
    elif bot_username:
        tg_bot_url = f"https://t.me/{bot_username}"
    else:
        tg_bot_url = ""

    catalog_url = str(site.get("catalog_url", "")).strip()
    return {
        "bot_username": bot_username,
        "tg_bot_url": tg_bot_url,
        "catalog_url": catalog_url,
        "catalog_hover_blur_enabled": catalog_hover_blur_enabled,
    }


def _allow_unsafe_eval() -> bool:
    site = SETTINGS.get("site", {}) if isinstance(SETTINGS.get("site"), dict) else {}
    return _as_bool(site.get("csp_allow_unsafe_eval", False), default=False)


def _clean_text(value: Any, max_len: int) -> str:
    text = str(value or "").strip()
    text = " ".join(text.split())
    if len(text) > max_len:
        text = text[:max_len]
    return text


def _is_same_origin_request() -> bool:
    origin = (request.headers.get("Origin") or "").strip()
    if not origin:
        return True
    return origin.rstrip("/") == request.host_url.rstrip("/")


def _csrf_token() -> str:
    existing = (request.cookies.get(CSRF_COOKIE_NAME) or "").strip()
    if existing:
        return existing
    return secrets.token_urlsafe(32)


def _attach_csrf_cookie(response):
    response.set_cookie(
        CSRF_COOKIE_NAME,
        _csrf_token(),
        max_age=60 * 60 * 24,
        secure=request.is_secure,
        httponly=False,
        samesite="Strict",
    )
    return response


def _require_csrf_token() -> bool:
    cookie_token = (request.cookies.get(CSRF_COOKIE_NAME) or "").strip()
    header_token = (request.headers.get("X-CSRF-Token") or "").strip()
    if not cookie_token:
        return False
    return bool(header_token) and secrets.compare_digest(cookie_token, header_token)


@app.after_request
def add_security_headers(response):
    script_src_parts = ["'self'"]
    if _allow_unsafe_eval():
        script_src_parts.append("'unsafe-eval'")
    script_src = " ".join(script_src_parts)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["X-XSS-Protection"] = "0"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers[
        "Content-Security-Policy"
    ] = (
        f"default-src 'self'; script-src {script_src}; img-src 'self' https: data:; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com data:; connect-src 'self'; "
        "frame-ancestors 'self'; base-uri 'self'; form-action 'self';"
    )
    return response


def get_db_connection() -> MySQLConnection:
    db = SETTINGS.get("database", {})
    return mysql.connector.connect(
        host=str(db.get("host", "localhost")),
        port=int(db.get("port", 3306)),
        user=str(db.get("user", "root")),
        password=str(db.get("password", "")),
        database=str(db.get("database", "tg_shop")),
    )


def get_bot_username() -> str:
    return str(SETTINGS.get("bot_username", "")).strip()


def init_schema() -> None:
    statements = [
        """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            telegram_id BIGINT NOT NULL UNIQUE,
            username VARCHAR(255) DEFAULT '',
            language VARCHAR(10) DEFAULT 'en',
            name VARCHAR(255) DEFAULT '',
            phone VARCHAR(50) DEFAULT '',
            email VARCHAR(255) DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS cart_items (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            product_id INT NOT NULL,
            quantity INT NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uq_cart_user_product (user_id, product_id),
            KEY idx_cart_user_id (user_id),
            KEY idx_cart_product_id (product_id),
            CONSTRAINT fk_cart_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            CONSTRAINT fk_cart_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            status VARCHAR(50) NOT NULL DEFAULT 'created',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            KEY idx_orders_user_id (user_id),
            CONSTRAINT fk_orders_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS order_items (
            id INT AUTO_INCREMENT PRIMARY KEY,
            order_id INT NOT NULL,
            product_id INT NOT NULL,
            quantity INT NOT NULL,
            price DECIMAL(10,2) DEFAULT NULL,
            KEY idx_order_items_order_id (order_id),
            KEY idx_order_items_product_id (product_id),
            CONSTRAINT fk_order_items_order FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
            CONSTRAINT fk_order_items_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
        """,
    ]

    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        for statement in statements:
            cursor.execute(statement)
        connection.commit()
    finally:
        cursor.close()
        connection.close()


init_schema()


def resolve_lang(raw_lang: str | None) -> str:
    lang = str(raw_lang or "en").strip().lower()
    return lang if lang in SUPPORTED_LANGS else "en"


def fetch_products(category: str | None = None, lang: str = "en") -> list[dict[str, Any]]:
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = (
        "SELECT p.id, p.category, p.price, p.img, p.is_discount, p.discount_price, p.rank, "
        "p.quantity, p.upload_date, p.active, p.sku, "
        "COALESCE(pt_req.name, pt_en.name) AS name, "
        "COALESCE(pt_req.description, pt_en.description) AS description "
        "FROM products p "
        "LEFT JOIN product_translations pt_req ON pt_req.product_id = p.id AND pt_req.language_code = %s "
        "LEFT JOIN product_translations pt_en ON pt_en.product_id = p.id AND pt_en.language_code = 'en' "
        "WHERE p.active = 1 AND COALESCE(pt_req.name, pt_en.name) IS NOT NULL"
    )
    params: list[Any] = [lang]

    if category:
        query += " AND p.category = %s"
        params.append(category)

    query += " ORDER BY p.rank DESC, p.id DESC"

    cursor.execute(query, tuple(params))
    rows = cursor.fetchall()

    cursor.close()
    connection.close()
    return rows


def fetch_product_by_sku(sku: str, lang: str = "en") -> dict[str, Any] | None:
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT p.id, p.category, p.price, p.img, p.is_discount, p.discount_price, p.rank, "
        "p.quantity, p.upload_date, p.active, p.sku, "
        "COALESCE(pt_req.name, pt_en.name) AS name, "
        "COALESCE(pt_req.description, pt_en.description) AS description "
        "FROM products p "
        "LEFT JOIN product_translations pt_req ON pt_req.product_id = p.id AND pt_req.language_code = %s "
        "LEFT JOIN product_translations pt_en ON pt_en.product_id = p.id AND pt_en.language_code = 'en' "
        "WHERE p.active = 1 AND p.sku = %s AND COALESCE(pt_req.name, pt_en.name) IS NOT NULL",
        (lang, sku),
    )
    row = cursor.fetchone()

    cursor.close()
    connection.close()
    return row


@app.get("/")
def root() -> Any:
    response = make_response(send_from_directory(BASE_DIR, "index.html"))
    return _attach_csrf_cookie(response)

@app.get("/catalog")
def catalog_root() -> Any:
    return send_from_directory(BASE_DIR, "index.html")


@app.get("/index.html")
def index_page() -> Any:
    response = make_response(send_from_directory(BASE_DIR, "index.html"))
    return _attach_csrf_cookie(response)


@app.get("/product.html")
def product_page() -> Any:
    response = make_response(send_from_directory(BASE_DIR, "product.html"))
    return _attach_csrf_cookie(response)


@app.get("/csrf-token")
def csrf_token() -> Any:
    response = make_response(jsonify({"csrfToken": _csrf_token()}))
    return _attach_csrf_cookie(response)


@app.get("/api/config")
def api_config() -> Any:
    return jsonify(get_public_config())


@app.get("/shop-logo.jpg")
def shop_logo() -> Any:
    return send_from_directory(str(IMAGES_DIR), "logo_final.png")


@app.get("/favicon.png")
def favicon() -> Any:
    return send_from_directory(str(IMAGES_DIR), "logo_final.png")


@app.get("/favicon.ico")
def favicon_ico() -> Any:
    return send_from_directory(BASE_DIR, "favicon.ico")


@app.get("/apple-touch-icon.png")
def apple_touch_icon() -> Any:
    return send_from_directory(BASE_DIR, "apple-touch-icon.png")


@app.get("/products")
def get_products() -> Any:
    category = request.args.get("category", type=str)
    lang = resolve_lang(request.args.get("lang", type=str))

    if category and not CATEGORY_PATTERN.fullmatch(category):
        return jsonify({"error": "Invalid category"}), 400

    products = fetch_products(category=category, lang=lang)
    return jsonify(products)


@app.get("/product/<string:sku>")
def get_product(sku: str) -> Any:
    if not SKU_PATTERN.fullmatch(sku):
        return jsonify({"error": "Invalid product id"}), 400

    lang = resolve_lang(request.args.get("lang", type=str))
    product = fetch_product_by_sku(sku, lang=lang)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product)


def _parse_telegram_id(raw_value: Any) -> int:
    try:
        value = int(raw_value)
    except (TypeError, ValueError):
        return 0
    return value if value > 0 else 0


def _get_or_create_user_id(connection: MySQLConnection, telegram_id: int) -> int:
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO users (telegram_id)
            VALUES (%s)
            ON DUPLICATE KEY UPDATE telegram_id = VALUES(telegram_id)
            """,
            (telegram_id,),
        )
        cursor.execute("SELECT id FROM users WHERE telegram_id = %s", (telegram_id,))
        row = cursor.fetchone()
        return int(row[0]) if row else 0
    finally:
        cursor.close()


@app.get("/api/cart/get")
def api_cart_get() -> Any:
    lang = resolve_lang(request.args.get("lang", type=str))
    tg_query = _parse_telegram_id(request.args.get("tg", type=str))
    if tg_query <= 0:
        return jsonify({"error": "telegram_id is required"}), 400

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT c.product_id AS id,
                   c.quantity AS qty,
                   p.sku,
                   p.img,
                   p.price,
                   p.is_discount,
                   p.discount_price,
                   p.quantity AS available,
                   COALESCE(pt_req.name, pt_en.name, CONCAT('Product #', p.id)) AS name
            FROM cart_items c
            JOIN users u ON u.id = c.user_id
            JOIN products p ON p.id = c.product_id
            LEFT JOIN product_translations pt_req
                   ON pt_req.product_id = p.id AND pt_req.language_code = %s
            LEFT JOIN product_translations pt_en
                   ON pt_en.product_id = p.id AND pt_en.language_code = 'en'
            WHERE u.telegram_id = %s
            ORDER BY c.id ASC
            """,
            (lang, tg_query),
        )
        rows = cursor.fetchall() or []

        items: list[dict[str, Any]] = []
        for row in rows:
            items.append(
                {
                    "id": int(row["id"]),
                    "qty": int(row["qty"]),
                    "sku": str(row.get("sku") or ""),
                    "name": str(row.get("name") or ""),
                    "img": str(row.get("img") or ""),
                    "price": float(row.get("price") or 0),
                    "is_discount": int(row.get("is_discount") or 0),
                    "discount_price": float(row.get("discount_price") or 0),
                    "available": int(row.get("available") or 0),
                }
            )

        return jsonify({"items": items, "telegram_id": tg_query}), 200
    finally:
        cursor.close()
        connection.close()


@app.post("/api/cart/add")
def api_cart_add() -> Any:
    if request.mimetype != "application/json":
        return jsonify({"error": "Unsupported Media Type"}), 415

    payload = request.get_json(silent=True) or {}
    product_id = int(payload.get("product_id", 0) or 0)
    quantity = int(payload.get("quantity", 0) or 0)

    if product_id <= 0:
        return jsonify({"error": "Invalid product_id"}), 400
    if quantity <= 0:
        return jsonify({"error": "Invalid quantity"}), 400

    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        telegram_id = _parse_telegram_id(payload.get("telegram_id"))
        if telegram_id <= 0:
            return jsonify({"error": "telegram_id is required"}), 400

        user_id = _get_or_create_user_id(connection, telegram_id)
        if user_id <= 0:
            return jsonify({"error": "Unable to resolve user"}), 500

        cursor.execute("SELECT id FROM products WHERE id = %s", (product_id,))
        if cursor.fetchone() is None:
            return jsonify({"error": "Product not found"}), 404

        cursor.execute(
            """
            INSERT INTO cart_items (user_id, product_id, quantity)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE quantity = quantity + VALUES(quantity)
            """,
            (user_id, product_id, quantity),
        )
        connection.commit()
        return jsonify({"status": "ok"}), 201
    finally:
        cursor.close()
        connection.close()


@app.post("/api/cart/sync")
def api_cart_sync() -> Any:
    if request.mimetype != "application/json":
        return jsonify({"error": "Unsupported Media Type"}), 415

    payload = request.get_json(silent=True) or {}
    raw_items = payload.get("items", [])

    if not isinstance(raw_items, list):
        return jsonify({"error": "Invalid items"}), 400

    normalized_items: list[tuple[int, int]] = []
    for raw_item in raw_items[:200]:
        if not isinstance(raw_item, dict):
            continue

        product_id = int(raw_item.get("product_id", raw_item.get("id", 0)) or 0)
        quantity = int(raw_item.get("quantity", raw_item.get("qty", 0)) or 0)
        if product_id <= 0 or quantity <= 0:
            continue
        normalized_items.append((product_id, quantity))

    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        connection.start_transaction()

        telegram_id = _parse_telegram_id(payload.get("telegram_id"))
        if telegram_id <= 0:
            connection.rollback()
            return jsonify({"error": "telegram_id is required"}), 400

        user_id = _get_or_create_user_id(connection, telegram_id)
        if user_id <= 0:
            connection.rollback()
            return jsonify({"error": "Unable to resolve user"}), 500

        valid_items: list[tuple[int, int]] = []
        for product_id, quantity in normalized_items:
            cursor.execute("SELECT id FROM products WHERE id = %s", (product_id,))
            if cursor.fetchone() is None:
                continue
            valid_items.append((product_id, quantity))

        cursor.execute("DELETE FROM cart_items WHERE user_id = %s", (user_id,))
        if valid_items:
            cursor.executemany(
                """
                INSERT INTO cart_items (user_id, product_id, quantity)
                VALUES (%s, %s, %s)
                """,
                [(user_id, product_id, quantity) for product_id, quantity in valid_items],
            )

        connection.commit()
        return jsonify({"status": "ok", "items": len(valid_items)}), 200
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    init_schema()
    app.run(host="127.0.0.1", port=5000, debug=False)
