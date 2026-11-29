import {
  appState,
  initTelegramContextFromUrl,
  loadLanguageFromStorage,
  replaceCart,
  setLanguage,
  setTranslations,
  t,
} from "./state.js";
import { addToCart, syncCartWithProducts } from "./cart.js";
import { applyCategoryFilter, recommendedFromSameCategory, setActiveCategory } from "./filters.js";
import {
  applyI18n,
  bindCartModal,
  bindCopyCodes,
  bindLanguageMenu,
  renderCart,
  renderCatalog,
  renderCategories,
  renderProductDetails,
  renderRecommended,
  showToast,
  updateCartCount,
} from "./ui.js";

let siteConfig = {
  tg_bot_url: "",
  catalog_hover_blur_enabled: true,
};

async function fetchSiteConfig() {
  const response = await fetch("/api/config");
  if (!response.ok) {
    siteConfig = { tg_bot_url: "", catalog_hover_blur_enabled: true };
    return;
  }

  const payload = await response.json();
  siteConfig = {
    tg_bot_url: String(payload.tg_bot_url || "").trim(),
    catalog_hover_blur_enabled: Boolean(payload.catalog_hover_blur_enabled ?? true),
  };
}

function applyHeaderLinks() {
  const tgBotUrl = siteConfig.tg_bot_url;
  if (!tgBotUrl) return;

  document.querySelectorAll("a.tg-btn").forEach((node) => {
    if (!(node instanceof HTMLAnchorElement)) return;
    node.href = tgBotUrl;
  });
}

function applyVisualSettings() {
  if (siteConfig.catalog_hover_blur_enabled) {
    document.body.classList.remove("catalog-hover-blur-disabled");
    return;
  }
  document.body.classList.add("catalog-hover-blur-disabled");
}

async function fetchProducts() {
  const response = await fetch(`/products?lang=${encodeURIComponent(appState.lang)}`);
  const data = await response.json();
  appState.allProducts = Array.isArray(data) ? data : [];
  appState.allProducts.sort((a, b) => Number(b.rank || 0) - Number(a.rank || 0));
}

async function fetchCategories() {
  const response = await fetch("data/categories.json");
  appState.categories = await response.json();
}

async function fetchProduct(sku) {
  const response = await fetch(`/product/${encodeURIComponent(sku)}?lang=${encodeURIComponent(appState.lang)}`);
  if (!response.ok) return null;
  return response.json();
}

async function fetchLanguagePack() {
  const response = await fetch(`data/lang/${appState.lang}.json`);
  if (!response.ok) {
    setTranslations({});
    return;
  }

  const pack = await response.json();
  setTranslations(pack);
}

async function fetchServerCart() {
  if (!appState.telegramId) {
    return;
  }

  const response = await fetch(
    `/api/cart/get?tg=${encodeURIComponent(String(appState.telegramId))}&lang=${encodeURIComponent(appState.lang)}`
  );
  if (!response.ok) {
    return;
  }

  const payload = await response.json();
  replaceCart(Array.isArray(payload.items) ? payload.items : []);
}

async function syncCartToServer() {
  if (!appState.telegramId) return;

  await fetch("/api/cart/sync", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      telegram_id: appState.telegramId,
      items: appState.cart.map((item) => ({
        product_id: Number(item.id),
        quantity: Number(item.qty),
      })),
    }),
  });
}

function openProduct(sku) {
  const params = new URLSearchParams();
  params.set("sku", String(sku || ""));
  if (appState.telegramId) {
    params.set("tg", String(appState.telegramId));
  }
  window.location.href = `product.html?${params.toString()}`;
}

async function handleCategorySelect(categoryId) {
  setActiveCategory(categoryId);
  renderCategories(handleCategorySelect);
  renderCatalog(openProduct);
}

function handleCategorySelectFromProduct(categoryId) {
  const params = new URLSearchParams();
  if (categoryId !== "all") {
    params.set("category", categoryId);
  }
  if (appState.telegramId) {
    params.set("tg", String(appState.telegramId));
  }
  const query = params.toString();
  window.location.href = query ? `index.html?${query}` : "index.html";
}

function refreshCartUI() {
  renderCart();
  updateCartCount();
}

function setProductPageTitle(productName) {
  const normalizedName = String(productName || "").trim();
  document.title = normalizedName || t("site_title");
}

function bindScrollTopButton() {
  const button = document.getElementById("scroll-top-btn");
  if (!button) return;

  const toggle = () => {
    if (window.scrollY > 400) {
      button.classList.add("show");
    } else {
      button.classList.remove("show");
    }
  };

  window.addEventListener("scroll", toggle);
  button.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
  toggle();
}

async function initCatalogPage() {
  bindScrollTopButton();
  await fetchProducts();
  syncCartWithProducts(appState.allProducts);

  const preselected = new URLSearchParams(window.location.search).get("category") || "all";
  const exists = preselected === "all" || appState.categories.some((cat) => cat.key === preselected);
  setActiveCategory(exists ? preselected : "all");

  renderCategories(handleCategorySelect);
  renderCatalog(openProduct);
  refreshCartUI();
}

async function initProductPage() {
  await fetchProducts();
  syncCartWithProducts(appState.allProducts);

  const sku = new URLSearchParams(window.location.search).get("sku");
  if (!sku) {
    setProductPageTitle("");
    const container = document.getElementById("product-detail");
    if (container) container.textContent = t("product_id_missing");
    return;
  }

  const product = await fetchProduct(sku);
  if (!product) {
    setProductPageTitle("");
    const container = document.getElementById("product-detail");
    if (container) container.textContent = t("product_not_found");
    return;
  }

  setProductPageTitle(product.name);

  renderProductDetails(product, {
    onAdd: async (selectedProduct, qty) => {
      if (!appState.telegramId) {
        showToast(t("cart_bot_only"));
        return;
      }

      const result = addToCart(selectedProduct, qty);
      if (!result.ok && result.error) {
        const rawError = String(result.error);
        if (rawError.startsWith("max_available:")) {
          const amount = rawError.split(":", 2)[1] || "0";
          showToast(`${t("max_available")}: ${amount}`);
        } else if (rawError === "item_not_found") {
          showToast(t("item_not_found"));
        } else {
          showToast(rawError);
        }
        return;
      }
      await syncCartToServer();
      await fetchServerCart();
      refreshCartUI();
      showToast(t("added_to_cart"));
    },
  });

  renderRecommended(recommendedFromSameCategory(product, 4), openProduct);
  refreshCartUI();
}

async function initApp() {
  await fetchSiteConfig();
  initTelegramContextFromUrl();
  loadLanguageFromStorage();
  await fetchLanguagePack();
  if (appState.telegramId) {
    await fetchServerCart();
  } else {
    replaceCart([]);
  }

  applyI18n();
  applyHeaderLinks();
  applyVisualSettings();
  bindCartModal();
  bindCopyCodes();
  bindLanguageMenu(async (lang) => {
    setLanguage(lang);
    await fetchLanguagePack();
    if (appState.telegramId) {
      await fetchServerCart();
    }
    applyI18n();

    await fetchProducts();
    syncCartWithProducts(appState.allProducts);

    const page = document.body.dataset.page;
    if (page === "catalog") {
      applyCategoryFilter();
      renderCategories(handleCategorySelect);
      renderCatalog(openProduct);
      refreshCartUI();
      return;
    }

    if (page === "product") {
      renderCategories(handleCategorySelectFromProduct);
      await initProductPage();
      return;
    }

    refreshCartUI();
  });

  await fetchCategories();

  const page = document.body.dataset.page;
  if (page === "catalog") {
    await initCatalogPage();
    return;
  }

  if (page === "product") {
    renderCategories(handleCategorySelectFromProduct);
    await initProductPage();
    return;
  }

  refreshCartUI();
}

document.addEventListener("DOMContentLoaded", () => {
  initApp().catch(() => {
    showToast(t("error_loading"));
  });
});
