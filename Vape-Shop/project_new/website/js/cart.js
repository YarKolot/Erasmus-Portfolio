import { appState, saveCartToStorage } from "./state.js";

export function itemUnitPrice(item) {
  if (Number(item.is_discount) === 1 && Number(item.discount_price) > 0) {
    return Number(item.discount_price);
  }
  return Number(item.price);
}

export function cartTotal() {
  return appState.cart.reduce((sum, item) => sum + itemUnitPrice(item) * Number(item.qty), 0);
}

export function cartCount() {
  return appState.cart.reduce((sum, item) => sum + Number(item.qty), 0);
}

export function buildOrderCodes() {
  return appState.cart
    .map((item) => `${String(Number(item.qty)).padStart(2, "0")}${item.sku}`)
    .join("\n");
}

export function syncCartWithProducts(products) {
  const productMap = new Map(products.map((product) => [Number(product.id), product]));
  appState.cart.forEach((item) => {
    const fresh = productMap.get(Number(item.id));
    if (!fresh) return;
    item.available = Number(fresh.quantity || 0);
    item.price = Number(fresh.price || 0);
    item.is_discount = Number(fresh.is_discount || 0);
    item.discount_price = Number(fresh.discount_price || 0);
    item.img = fresh.img;
    item.name = fresh.name;
  });
  saveCartToStorage();
}

export function addToCart(product, qty) {
  const requested = Math.max(1, Number(qty || 1));
  const available = Number(product.quantity || 0);
  const existing = appState.cart.find((item) => Number(item.id) === Number(product.id));
  const current = existing ? Number(existing.qty) : 0;

  if (current + requested > available) {
    return { ok: false, error: `max_available:${available}` };
  }

  if (existing) {
    existing.qty = current + requested;
  } else {
    appState.cart.push({
      id: Number(product.id),
      name: product.name,
      sku: product.sku,
      img: product.img,
      price: Number(product.price || 0),
      is_discount: Number(product.is_discount || 0),
      discount_price: Number(product.discount_price || 0),
      available,
      qty: requested,
    });
  }

  saveCartToStorage();
  return { ok: true };
}

export function changeCartQuantity(productId, delta) {
  const item = appState.cart.find((entry) => Number(entry.id) === Number(productId));
  if (!item) return { ok: false, error: "item_not_found" };

  const nextQty = Number(item.qty) + Number(delta);
  if (nextQty <= 0) {
    removeCartItem(productId);
    return { ok: true };
  }

  if (nextQty > Number(item.available)) {
    return { ok: false, error: `max_available:${item.available}` };
  }

  item.qty = nextQty;
  saveCartToStorage();
  return { ok: true };
}

export function setCartQuantity(productId, qty) {
  const item = appState.cart.find((entry) => Number(entry.id) === Number(productId));
  if (!item) return { ok: false, error: "item_not_found" };

  const nextQty = Math.max(1, Number(qty || 1));
  if (nextQty > Number(item.available)) {
    return { ok: false, error: `max_available:${item.available}` };
  }

  item.qty = nextQty;
  saveCartToStorage();
  return { ok: true };
}

export function removeCartItem(productId) {
  appState.cart = appState.cart.filter((entry) => Number(entry.id) !== Number(productId));
  saveCartToStorage();
}

export function clearCart() {
  appState.cart = [];
  saveCartToStorage();
}
