from collections.abc import Iterable
from typing import Any

import mysql.connector
from mysql.connector.connection import MySQLConnection

from settings import get_database_settings


def get_connection() -> MySQLConnection:
    db_settings = get_database_settings()
    return mysql.connector.connect(
        host=db_settings.get("host", "localhost"),
        port=int(db_settings.get("port", 3306)),
        user=db_settings.get("user", "root"),
        password=db_settings.get("password", ""),
        database=db_settings.get("database", "tg_shop"),
    )


def init_schema() -> None:
    statements: Iterable[str] = (
        """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            telegram_id BIGINT NOT NULL UNIQUE,
            username VARCHAR(255) DEFAULT '',
            language VARCHAR(10) DEFAULT 'en',
            name VARCHAR(255) DEFAULT '',
            phone VARCHAR(50) DEFAULT '',
            email VARCHAR(255) DEFAULT '',
            delivery_method_key VARCHAR(32) DEFAULT '',
            address VARCHAR(255) DEFAULT '',
            locker_address VARCHAR(255) DEFAULT '',
            first_name VARCHAR(255) DEFAULT '',
            last_name VARCHAR(255) DEFAULT '',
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
    )

    connection = get_connection()
    cursor = connection.cursor()
    try:
        for statement in statements:
            cursor.execute(statement)

        cursor.execute(
            """
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users'
            """
        )
        existing_columns = {str(row[0]) for row in (cursor.fetchall() or [])}

        required_columns: dict[str, str] = {
            "delivery_method_key": "VARCHAR(32) DEFAULT ''",
            "address": "VARCHAR(255) DEFAULT ''",
            "locker_address": "VARCHAR(255) DEFAULT ''",
            "first_name": "VARCHAR(255) DEFAULT ''",
            "last_name": "VARCHAR(255) DEFAULT ''",
        }
        for column_name, column_ddl in required_columns.items():
            if column_name in existing_columns:
                continue
            cursor.execute(f"ALTER TABLE users ADD COLUMN {column_name} {column_ddl}")

        connection.commit()
    finally:
        cursor.close()
        connection.close()


def upsert_user(telegram_id: int, username: str = "", language: str = "en") -> int:
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO users (telegram_id, username, language)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
                username = COALESCE(NULLIF(VALUES(username), ''), username),
                language = VALUES(language)
            """,
            (telegram_id, username, language),
        )
        connection.commit()

        cursor.execute("SELECT id FROM users WHERE telegram_id = %s", (telegram_id,))
        row = cursor.fetchone()
        return int(row[0]) if row else 0
    finally:
        cursor.close()
        connection.close()


def save_user_profile(
    telegram_id: int,
    *,
    username: str,
    language: str,
    name: str,
    phone: str,
    email: str,
    delivery_method_key: str,
    address: str,
    locker_address: str,
    first_name: str,
    last_name: str,
) -> None:
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO users (
                telegram_id,
                username,
                language,
                name,
                phone,
                email,
                delivery_method_key,
                address,
                locker_address,
                first_name,
                last_name
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                username = VALUES(username),
                language = VALUES(language),
                name = VALUES(name),
                phone = VALUES(phone),
                email = VALUES(email),
                delivery_method_key = VALUES(delivery_method_key),
                address = VALUES(address),
                locker_address = VALUES(locker_address),
                first_name = VALUES(first_name),
                last_name = VALUES(last_name)
            """,
            (
                telegram_id,
                username,
                language,
                name,
                phone,
                email,
                delivery_method_key,
                address,
                locker_address,
                first_name,
                last_name,
            ),
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()


def get_user_cart(telegram_id: int, language_code: str = "en") -> list[tuple[str, int]]:
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            SELECT COALESCE(pt_req.name, pt_en.name) AS product_name, c.quantity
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
            (language_code, telegram_id),
        )
        rows = cursor.fetchall()
        return [(str(name or "Unknown product"), int(quantity or 0)) for name, quantity in rows]
    finally:
        cursor.close()
        connection.close()


def get_user_cart_count(telegram_id: int) -> int:
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            SELECT COALESCE(SUM(c.quantity), 0)
            FROM cart_items c
            JOIN users u ON u.id = c.user_id
            WHERE u.telegram_id = %s
            """,
            (telegram_id,),
        )
        row = cursor.fetchone()
        return int(row[0] if row else 0)
    finally:
        cursor.close()
        connection.close()


def get_user_contact_data(telegram_id: int) -> dict[str, str] | None:
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT username, name, phone, email,
                   delivery_method_key, address, locker_address, first_name, last_name
            FROM users
            WHERE telegram_id = %s
            """,
            (telegram_id,),
        )
        row = cursor.fetchone()
        if not row:
            return None
        return {
            "username": str(row.get("username") or "").strip(),
            "name": str(row.get("name") or "").strip(),
            "phone": str(row.get("phone") or "").strip(),
            "email": str(row.get("email") or "").strip(),
            "delivery_method_key": str(row.get("delivery_method_key") or "").strip(),
            "address": str(row.get("address") or "").strip(),
            "locker_address": str(row.get("locker_address") or "").strip(),
            "first_name": str(row.get("first_name") or "").strip(),
            "last_name": str(row.get("last_name") or "").strip(),
        }
    finally:
        cursor.close()
        connection.close()


def get_user_language(telegram_id: int) -> str | None:
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT language FROM users WHERE telegram_id = %s", (telegram_id,))
        row = cursor.fetchone()
        if not row:
            return None
        value = str(row[0] or "").strip().lower()
        return value or None
    finally:
        cursor.close()
        connection.close()


def create_order_from_cart(telegram_id: int) -> tuple[int, list[dict[str, Any]]]:
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        connection.start_transaction()

        cursor.execute("SELECT id FROM users WHERE telegram_id = %s", (telegram_id,))
        user_row = cursor.fetchone()
        if not user_row:
            connection.rollback()
            return 0, []

        user_id = int(user_row["id"])

        cursor.execute(
            """
            SELECT c.product_id, c.quantity,
                   IF(p.is_discount = 1 AND p.discount_price IS NOT NULL AND p.discount_price > 0,
                      p.discount_price,
                      p.price) AS item_price,
                   COALESCE(pt_en.name, CONCAT('Product #', c.product_id)) AS product_name
            FROM cart_items c
            JOIN products p ON p.id = c.product_id
            LEFT JOIN product_translations pt_en
                ON pt_en.product_id = p.id AND pt_en.language_code = 'en'
            WHERE c.user_id = %s
            ORDER BY c.id ASC
            """,
            (user_id,),
        )
        cart_rows = cursor.fetchall() or []
        if not cart_rows:
            connection.rollback()
            return 0, []

        cursor.execute(
            "INSERT INTO orders (user_id, status) VALUES (%s, 'created')",
            (user_id,),
        )
        order_id = int(cursor.lastrowid)

        for row in cart_rows:
            cursor.execute(
                """
                INSERT INTO order_items (order_id, product_id, quantity, price)
                VALUES (%s, %s, %s, %s)
                """,
                (order_id, int(row["product_id"]), int(row["quantity"]), row["item_price"]),
            )

        cursor.execute("DELETE FROM cart_items WHERE user_id = %s", (user_id,))
        connection.commit()

        result_items: list[dict[str, Any]] = []
        for row in cart_rows:
            result_items.append(
                {
                    "product_id": int(row["product_id"]),
                    "quantity": int(row["quantity"]),
                    "price": float(row["item_price"] or 0),
                    "name": str(row.get("product_name") or "").strip(),
                }
            )
        return order_id, result_items
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


