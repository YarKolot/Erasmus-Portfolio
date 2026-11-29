# Cloud Zone Vape Shop — Telegram Bot & E-commerce Web App

Online vape store with a Telegram bot and a web catalog. Developed for a live retail business that I co-managed with friends; the store is now closed, but the code and a partially working site remain: https://cloudzone.free.nf/index.php

## Overview

- Telegram bot built with **aiogram 3** (Python): multi-step order forms, cart, delivery profile, localization (RU/UA/PL/EN).
- Web catalog: first version on **Flask + MySQL** (cart editor via WebView), later rewritten in **PHP** for simple shared hosting.
- Shared **MySQL/MariaDB** database for products, translations, cart, orders, and users.
- Bot and website integrated via URLs with `tg=<telegram_id>` and cart API.

## Tech Stack

- **Backend v1:** Python, Flask, mysql-connector-python
- **Backend v2:** PHP (shared hosting), `.htaccess`
- **Bot:** Python, aiogram 3, FSM, callbacks
- **Database:** MySQL/MariaDB
- **Frontend:** HTML/CSS/JS, Telegram WebApp/WebView
- **Localization:** JSON files for 4 languages

## Architecture

```
project/              # Version 1 (Flask)
  bot/                # aiogram bot
  website/            # Flask API + static frontend
project_new/          # Version 2 (PHP)
  bot/                # adapted bot
  website/            # PHP site + api/*.php
```

## Features

- Product catalog with categories, prices, discounts, stock, images.
- Multilingual product names/descriptions (`product_translations`).
- Cart stored in DB, synced between website and bot.
- Checkout with delivery options: pickup / home delivery / InPost.
- Customer profile: name, Telegram, phone, email, address/locker.
- Saved data reuse for repeat orders.
- Order submission to an admin Telegram channel with full summary.
- Order cooldown and field validation.
- CSRF tokens, CSP and security headers in the Flask version.

## Database

- `db_project/` — database structure for version 1 (Flask).
- `db_project_new/` — database structure for version 2 (PHP).

Tables: `users`, `products`, `product_translations`, `cart_items`, `orders`, `order_items`, `user_links`, `site_order_handoffs`, `promocodes`.

## Running Locally

The bot is currently offline because its hosting expired. It can still be run locally:

0. Clone the repository:
   ```bash
   git clone https://github.com/YarKolot/Erasmus-Portfolio.git
   cd Erasmus-Portfolio/Vape-Shop
   ```
1. Create a MySQL/MariaDB database and import the SQL from `db_project/` (v1) or `db_project_new/` (v2).
2. Configure `project/settings.json` or `project_new/settings.json` (bot token, DB credentials, site URLs).
3. Install dependencies and run the bot and (for v1) the Flask backend.

## Watermark Adder

`wm_adder/` — a small Python/Pillow utility that batch-applies a tiled "Cloud Zone" watermark to product images before publishing them to the catalog.

## Notes

- Secrets in `settings.json` are for local development only; use env vars in production.
- Project archived with the store; code kept as portfolio.