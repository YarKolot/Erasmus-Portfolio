import { appState, formatPricePLN, replaceCart, t } from "./state.js";
import {
  cartCount,
  cartTotal,
  clearCart,
  itemUnitPrice,
  removeCartItem,
  setCartQuantity,
} from "./cart.js";

let toastTimer = null;
let qtyInputCounter = 0;

function safeImageUrl(rawUrl) {
  const candidate = String(rawUrl || "").trim();
  if (!candidate) return "";

  try {
    const resolved = new URL(candidate, window.location.origin);
    const protocol = resolved.protocol.toLowerCase();
    if (protocol !== "http:" && protocol !== "https:") {
      return "";
    }
    return resolved.toString();
  } catch {
    return "";
  }
}

function resolveErrorMessage(rawError) {
  const text = String(rawError || "");
  if (text.startsWith("max_available:")) {
    const value = text.split(":", 2)[1] || "0";
    return `${t("max_available")}: ${value}`;
  }

  if (text === "item_not_found") {
    return t("item_not_found");
  }

  return text;
}

async function syncCartToServer() {
  if (!appState.telegramId) {
    return;
  }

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

async function refreshCartFromServer() {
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

export function bindCartModal() {
  const openBtn = document.getElementById("open-cart-btn");
  const closeBtn = document.getElementById("close-cart-btn");
  const modal = document.getElementById("cart-modal");
  const backdrop = document.getElementById("backdrop");

  if (!openBtn || !closeBtn || !modal || !backdrop) return;

  const open = () => {
    const finishOpen = () => {
      backdrop.classList.remove("hidden");
      modal.classList.add("open");
      renderCart();
      updateCartCount();
    };

    if (appState.telegramId) {
      refreshCartFromServer().then(finishOpen).catch(finishOpen);
      return;
    }

    finishOpen();
  };

  const close = () => {
    backdrop.classList.add("hidden");
    modal.classList.remove("open");
  };

  openBtn.addEventListener("click", open);
  closeBtn.addEventListener("click", close);
  backdrop.addEventListener("click", close);
}

export function bindCopyCodes() {
  const clearBtn = document.getElementById("clear-cart-btn");

  if (clearBtn) {
    clearBtn.addEventListener("click", async () => {
      clearCart();
      await syncCartToServer();
      renderCart();
      updateCartCount();
    });
  }
}

export function bindLanguageMenu(onSelectLanguage) {
  const toggle = document.getElementById("lang-toggle");
  const menu = document.getElementById("lang-menu");
  if (!toggle || !menu) return;

  const closeMenu = () => menu.classList.add("hidden");

  toggle.addEventListener("click", (event) => {
    event.stopPropagation();
    menu.classList.toggle("hidden");
  });

  menu.querySelectorAll("button[data-lang]").forEach((button) => {
    button.addEventListener("click", async () => {
      const selected = button.getAttribute("data-lang");
      if (!selected) return;
      closeMenu();
      await onSelectLanguage(selected);
    });
  });

  document.addEventListener("click", (event) => {
    if (!menu.contains(event.target) && event.target !== toggle) {
      closeMenu();
    }
  });
}

export function applyI18n() {
  document.documentElement.lang = appState.lang;

  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const key = element.getAttribute("data-i18n");
    if (!key) return;
    element.textContent = t(key);
  });

  const title = document.querySelector("title[data-i18n]");
  if (title) {
    const key = title.getAttribute("data-i18n");
    if (key) {
      title.textContent = t(key);
    }
  }

  const activeLang = document.getElementById("lang-toggle");
  if (activeLang) {
    activeLang.textContent = t(`lang_${appState.lang}`);
  }
}

export function renderCategories(onSelectCategory) {
  const nav = document.getElementById("category-nav");
  if (!nav) return;

  nav.innerHTML = "";
  nav.append(createCategoryButton("all", t("all"), onSelectCategory));

  appState.categories.forEach((category) => {
    const labelKey = `category_${category.key}`;
    nav.append(createCategoryButton(category.key, t(labelKey), onSelectCategory));
  });
}

function createCategoryButton(categoryId, label, onSelectCategory) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = `category-btn ${appState.activeCategory === categoryId ? "active" : ""}`;
  btn.textContent = label;
  btn.addEventListener("click", () => onSelectCategory(categoryId));
  return btn;
}

export function renderCatalog(onOpenProduct) {
  const grid = document.getElementById("catalog-grid");
  if (!grid) return;

  grid.innerHTML = "";
  grid.classList.remove("fade-in");
  void grid.offsetWidth;
  grid.classList.add("fade-in");

  appState.filteredProducts.forEach((product) => {
    grid.append(createProductCard(product, onOpenProduct));
  });
}

export function renderRecommended(products, onOpenProduct) {
  const grid = document.getElementById("recommended-grid");
  if (!grid) return;

  grid.innerHTML = "";
  products.forEach((product) => {
    grid.append(createProductCard(product, onOpenProduct));
  });
}

function createProductCard(product, onOpenProduct) {
  const card = document.createElement("article");
  card.className = "card";
  card.tabIndex = 0;

  card.addEventListener("click", () => onOpenProduct(product.sku));
  card.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      onOpenProduct(product.sku);
    }
  });

  const img = document.createElement("img");
  img.src = safeImageUrl(product.img) || "https://via.placeholder.com/500x500?text=Product";
  img.alt = product.name || "Product";

  const titleRow = document.createElement("div");
  titleRow.className = "card-title-row";

  const title = document.createElement("h3");
  title.textContent = product.name || "";
  titleRow.append(title);

  if (Number(product.is_discount || 0) === 1 && Number(product.discount_price || 0) > 0) {
    titleRow.append(createSaleBadge());
  }

  const priceLine = buildPriceLine(product);

  card.append(img, titleRow, priceLine);
  return card;
}

export function renderProductDetails(product, handlers) {
  const container = document.getElementById("product-detail");
  if (!container) return;

  const available = Number(product.quantity || 0);

  const layout = document.createElement("div");
  layout.className = "product-layout fade-in";

  const img = document.createElement("img");
  img.className = "product-image";
  img.src = safeImageUrl(product.img) || "https://via.placeholder.com/700x700?text=Product";
  img.alt = product.name || "Product";

  const content = document.createElement("div");

  const backLink = document.createElement("a");
  backLink.className = "back-link";
  backLink.href = appState.telegramId ? `index.html?tg=${encodeURIComponent(String(appState.telegramId))}` : "index.html";
  backLink.textContent = `← ${t("back_to_catalog")}`;

  const titleRow = document.createElement("div");
  titleRow.className = "product-title-row";

  const title = document.createElement("h1");
  title.textContent = product.name || "";
  titleRow.append(title);

  if (Number(product.is_discount || 0) === 1 && Number(product.discount_price || 0) > 0) {
    titleRow.append(createSaleBadge());
  }

  const desc = document.createElement("p");
  desc.textContent = product.description || t("no_description");

  const quantityInfo = document.createElement("p");
  if (available <= 0) {
    quantityInfo.className = "product-stock-out";
    quantityInfo.textContent = t("out_of_stock");
  } else {
    quantityInfo.textContent = `${t("available")}: ${available}`;
  }

  const qtyControl = createQuantityControl({
    initial: 1,
    min: 1,
    max: Math.max(1, available),
    onChange: () => {},
  });

  const addBtn = document.createElement("button");
  addBtn.className = "primary-btn";
  addBtn.type = "button";
  addBtn.textContent = t("add_to_cart");
  addBtn.disabled = available <= 0;
  addBtn.addEventListener("click", () => {
    handlers.onAdd(product, Number(qtyControl.input.value || 1));
  });

  const actionRow = document.createElement("div");
  actionRow.className = "qty-row";
  actionRow.append(qtyControl.root, addBtn);

  content.append(backLink, titleRow, desc, buildPriceLine(product), quantityInfo, actionRow);
  layout.append(img, content);

  container.innerHTML = "";
  container.append(layout);
}

export function renderCart() {
  const list = document.getElementById("cart-items");
  const total = document.getElementById("cart-total");
  if (!list || !total) return;

  list.innerHTML = "";

  if (appState.cart.length === 0) {
    list.textContent = t("cart_empty");
    total.textContent = formatPricePLN(0);
    return;
  }

  appState.cart.forEach((item) => {
    const block = document.createElement("article");
    block.className = "cart-item";

    const top = document.createElement("div");
    top.className = "cart-item-top";

    const img = document.createElement("img");
    img.className = "cart-item-image";
    img.src = safeImageUrl(item.img) || "https://via.placeholder.com/160x160?text=Item";
    img.alt = item.name || "Cart product";

    const info = document.createElement("div");
    info.className = "cart-item-info";

    const title = document.createElement("h4");
    title.textContent = item.name;

    const meta = document.createElement("p");
    meta.textContent = `${t("sku")}: ${item.sku} · ${formatPricePLN(itemUnitPrice(item))}`;

    const qtyControl = createQuantityControl({
      initial: Number(item.qty),
      min: 1,
      max: Number(item.available || 1),
      onChange: (next) => {
        const result = setCartQuantity(item.id, next);
        if (!result.ok && result.error) {
          showToast(resolveErrorMessage(result.error));
          return;
        }
        syncCartToServer().catch(() => {});
        renderCart();
        updateCartCount();
      },
    });

    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "secondary-btn item-remove";
    remove.textContent = t("remove");
    remove.addEventListener("click", () => {
      removeCartItem(item.id);
      syncCartToServer().catch(() => {});
      renderCart();
      updateCartCount();
    });

    const actions = document.createElement("div");
    actions.className = "cart-actions";
    actions.append(qtyControl.root, remove);

    info.append(title, meta, actions);
    top.append(img, info);
    block.append(top);
    list.append(block);
  });

  total.textContent = formatPricePLN(cartTotal());
}

function createQuantityControl({ initial, min, max, onChange }) {
  const root = document.createElement("div");
  root.className = "qty-pill";

  const inputId = `qty-input-${++qtyInputCounter}`;

  const minus = document.createElement("button");
  minus.type = "button";
  minus.className = "qty-btn";
  minus.dataset.qty = "minus";
  minus.textContent = "-";

  const input = document.createElement("input");
  input.type = "number";
  input.id = inputId;
  input.name = "quantity";
  input.setAttribute("aria-label", t("quantity"));
  input.setAttribute("inputmode", "numeric");
  input.autocomplete = "off";
  input.className = "qty-pill-input";
  input.min = String(min);
  input.max = String(max);
  input.value = String(initial);

  const plus = document.createElement("button");
  plus.type = "button";
  plus.className = "qty-btn";
  plus.dataset.qty = "plus";
  plus.textContent = "+";

  input.addEventListener("change", () => {
    const next = Math.max(min, Math.min(max, Number(input.value || min)));
    input.value = String(next);
    onChange(next);
  });

  minus.addEventListener("click", () => {
    const next = Math.max(min, Number(input.value || min) - 1);
    input.value = String(next);
    onChange(next);
  });

  plus.addEventListener("click", () => {
    const next = Math.min(max, Number(input.value || min) + 1);
    input.value = String(next);
    onChange(next);
  });

  root.append(minus, input, plus);
  return { root, input };
}

function buildPriceLine(product) {
  const line = document.createElement("div");
  line.className = "price-line";

  const price = Number(product.price || 0);
  const isDiscount = Number(product.is_discount || 0) === 1;
  const discountPrice = Number(product.discount_price || 0);

  const current = document.createElement("strong");
  current.className = "price-current";
  current.textContent = formatPricePLN(isDiscount && discountPrice > 0 ? discountPrice : price);
  const mainCol = document.createElement("div");
  mainCol.className = "price-col-main";
  mainCol.append(current);

  const secondaryCol = document.createElement("div");
  secondaryCol.className = "price-col-secondary";

  if (isDiscount && discountPrice > 0) {
    current.classList.add("discounted");

    const old = document.createElement("span");
    old.className = "old-price";
    old.textContent = formatPricePLN(price);
    secondaryCol.append(old);
  }

  line.append(mainCol, secondaryCol);

  return line;
}

function createSaleBadge() {
  const badge = document.createElement("span");
  badge.className = "discount-badge";
  badge.textContent = t("discount");
  return badge;
}

export function updateCartCount() {
  const countEl = document.getElementById("cart-count");
  if (!countEl) return;
  countEl.textContent = String(cartCount());
}

export function showToast(message) {
  const toast = document.getElementById("toast");
  if (!toast) return;

  toast.textContent = message;
  toast.classList.add("show");

  if (toastTimer) {
    window.clearTimeout(toastTimer);
  }
  toastTimer = window.setTimeout(() => {
    toast.classList.remove("show");
  }, 1400);
}
