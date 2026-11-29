# Website Module

This folder contains a catalog frontend and Flask backend used from the Telegram bot WebView.
The website is cart-editor only: it can browse products and edit cart data in DB, but it does not create orders.

## Run backend

1. Create and activate a Python environment.
2. Install dependencies:

   pip install -r requirements.txt

3. Configure bot/site/database settings in `project/settings.json`.
4. Ensure database has product tables (`products`, `product_translations`) and run integration schema from `db/bot_integration.sql` if needed.
5. Start API server:

   python app.py

6. Open in browser:

- http://127.0.0.1:5000/

## API

- GET /products
- GET /products?category=<name>
- GET /product/<sku>
- GET /api/cart/get?tg=<telegram_id>&lang=<lang>
- POST /api/cart/add
- POST /api/cart/sync

## Security hardening checklist

- Use a dedicated MariaDB user with minimum required privileges (`SELECT` for catalog queries, only required write permissions for cart workflow).
- Keep SQL parameterized (already used in backend) and reject malformed `sku`/`category` inputs at API boundary.
- Set production secrets via environment variables only (`DB_PASSWORD`, etc.), never commit credentials.
- Run Flask behind HTTPS reverse proxy (Nginx/Apache) and enable HSTS in proxy config.
- Restrict CORS/origin to same-origin for write endpoints and keep CSRF protections at edge if public forms are added later.
- Rotate logs and avoid storing full PII payloads in logs or API responses.
