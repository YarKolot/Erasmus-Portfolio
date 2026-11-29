<?php declare(strict_types=1); ?>
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title data-i18n="site_title">Cloud Zone Catalog</title>
    <link rel="icon" type="image/x-icon" href="favicon.ico?v=3" sizes="16x16 32x32 48x48 64x64" />
    <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png?v=3" />
    <link rel="stylesheet" href="style.css" />
  </head>
  <body data-page="product">
    <header class="site-header">
      <div class="header-top">
        <a class="logo" href="index.php" aria-label="Cloud Zone">
          <img class="logo-image" src="data/images/logo_final.png" alt="Logo" />
          <span class="logo-text" data-i18n="logo">Cloud Zone</span>
        </a>
        <div class="header-actions">
          <button id="open-cart-btn" class="cart-btn" type="button">
            🛒 <span data-i18n="cart">Cart</span> <span id="cart-count">0</span>
          </button>
          <a class="tg-btn" href="https://t.me/cloud_zone_shop_bot" target="_blank" rel="noopener noreferrer">
            <span data-i18n="tg_bot">TG Bot</span>
          </a>
          <div class="lang-menu-wrap">
            <button id="lang-toggle" class="tg-btn" type="button">EN</button>
            <div id="lang-menu" class="lang-menu hidden">
              <button type="button" data-lang="en" data-i18n="lang_en">EN</button>
              <button type="button" data-lang="ru" data-i18n="lang_ru">RU</button>
              <button type="button" data-lang="ua" data-i18n="lang_ua">UA</button>
              <button type="button" data-lang="pl" data-i18n="lang_pl">PL</button>
            </div>
          </div>
        </div>
      </div>
      <nav id="category-nav" class="category-nav" aria-label="Categories"></nav>
    </header>

    <main class="page-content">
      <section id="product-detail" class="product-detail" aria-live="polite"></section>
      <section class="recommended-block">
        <h2 data-i18n="recommended">Recommended</h2>
        <div id="recommended-grid" class="catalog-grid" aria-live="polite"></div>
      </section>
    </main>

    <div id="backdrop" class="backdrop hidden" aria-hidden="true"></div>

    <aside id="cart-modal" class="cart-modal" aria-label="Shopping cart">
      <div class="cart-header">
        <h2>🛒 <span data-i18n="your_cart">Your cart</span></h2>
        <button id="close-cart-btn" class="icon-btn" type="button">✕</button>
      </div>
      <p class="cart-note" data-i18n="cart_note">After selecting products, complete your order through the Telegram bot.</p>
      <p class="cart-note-extra" data-i18n="cart_delivery_notice">При сумме заказа большей 240 PLN доставка на дом бесплатная</p>
      <div id="cart-items" class="cart-items"></div>
      <div class="cart-footer">
        <p class="cart-total"><span data-i18n="total">Total</span>: <span id="cart-total">0.00 PLN</span></p>
        <div class="cart-footer-actions">
          <button id="clear-cart-btn" class="secondary-btn item-remove" type="button" data-i18n="clear_cart">Clear Cart</button>
          <button id="copy-codes-btn" class="secondary-btn item-remove" type="button" data-i18n="copy_codes">Copy Codes</button>
        </div>
      </div>
    </aside>

    <div id="toast" class="toast" role="status" aria-live="polite"></div>

    <script type="module" src="js/main.js"></script>
  </body>
</html>
