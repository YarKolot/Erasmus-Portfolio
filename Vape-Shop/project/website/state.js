export const CART_KEY = "tg_shop_cart";
export const LANG_KEY = "tg_shop_lang";

const SUPPORTED_LANGS = ["en", "ru", "ua", "pl"];

export const appState = {
  categories: [],
  allProducts: [],
  filteredProducts: [],
  activeCategory: "all",
  cart: [],
  lang: "en",
  i18n: {},
  telegramId: null,
};

export function initTelegramContextFromUrl() {
  const rawTg = new URLSearchParams(window.location.search).get("tg");
  const parsed = Number(rawTg || 0);
  appState.telegramId = Number.isInteger(parsed) && parsed > 0 ? parsed : null;
}

function sanitizeCart(rawCart) {
  if (!Array.isArray(rawCart)) {
    return [];
  }

  return rawCart.slice(0, 100).reduce((safeCart, rawItem) => {
    if (!rawItem || typeof rawItem !== "object") {
      return safeCart;
    }

    const id = Number(rawItem.id);
    const qty = Math.max(1, Math.min(999, Number(rawItem.qty || 1)));
    const available = Math.max(0, Number(rawItem.available || 0));
    if (!Number.isFinite(id) || id <= 0) {
      return safeCart;
    }

    safeCart.push({
      id,
      name: String(rawItem.name || "").slice(0, 120),
      sku: String(rawItem.sku || "").slice(0, 64),
      img: String(rawItem.img || "").slice(0, 500),
      price: Number(rawItem.price || 0),
      is_discount: Number(rawItem.is_discount || 0),
      discount_price: Number(rawItem.discount_price || 0),
      available,
      qty: available > 0 ? Math.min(qty, available) : qty,
    });

    return safeCart;
  }, []);
}

export function loadCartFromStorage() {
  try {
    const raw = localStorage.getItem(CART_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    appState.cart = sanitizeCart(parsed);
  } catch {
    appState.cart = [];
  }
}

export function saveCartToStorage() {
  localStorage.setItem(CART_KEY, JSON.stringify(appState.cart));
}

export function replaceCart(rawCart) {
  appState.cart = sanitizeCart(rawCart);
  saveCartToStorage();
}

export function loadLanguageFromStorage() {
  const saved = String(localStorage.getItem(LANG_KEY) || "en").toLowerCase();
  appState.lang = SUPPORTED_LANGS.includes(saved) ? saved : "en";
}

export function setLanguage(lang) {
  const normalized = String(lang || "en").toLowerCase();
  appState.lang = SUPPORTED_LANGS.includes(normalized) ? normalized : "en";
  localStorage.setItem(LANG_KEY, appState.lang);
}

export function setTranslations(translations) {
  appState.i18n = translations && typeof translations === "object" ? translations : {};
}

export function t(key) {
  return appState.i18n[key] || key;
}

export function formatPricePLN(value) {
  return `${Number(value || 0).toFixed(2)} PLN`;
}
