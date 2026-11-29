import { appState } from "./state.js";

function normalize(value) {
  return String(value || "")
    .trim()
    .toLowerCase();
}

function categoryMatches(productCategory, categoryKey) {
  const productNorm = normalize(productCategory);
  return productNorm === normalize(categoryKey);
}

export function applyCategoryFilter() {
  if (appState.activeCategory === "all") {
    appState.filteredProducts = [...appState.allProducts].sort((a, b) => Number(b.rank || 0) - Number(a.rank || 0));
    return;
  }

  const currentCategory = appState.categories.find((cat) => cat.key === appState.activeCategory);
  if (!currentCategory) {
    appState.filteredProducts = [];
    return;
  }

  appState.filteredProducts = appState.allProducts
    .filter((product) => categoryMatches(product.category, currentCategory.key))
    .sort((a, b) => Number(b.rank || 0) - Number(a.rank || 0));
}

export function setActiveCategory(categoryId) {
  appState.activeCategory = categoryId;
  applyCategoryFilter();
}

export function recommendedFromSameCategory(currentProduct, limit = 4) {
  const currentCategory = appState.categories.find((cat) => categoryMatches(currentProduct.category, cat.key));
  if (!currentCategory) {
    return [];
  }

  return appState.allProducts
    .filter((product) => Number(product.id) !== Number(currentProduct.id))
    .filter((product) => categoryMatches(product.category, currentCategory.key))
    .sort((a, b) => Number(b.rank || 0) - Number(a.rank || 0))
    .slice(0, limit);
}
