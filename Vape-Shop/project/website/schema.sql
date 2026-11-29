CREATE TABLE products (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    category VARCHAR(64),
    price DECIMAL(10,2) NOT NULL,
    img VARCHAR(500) DEFAULT 'data/images/example.jpg',
    is_discount TINYINT(1) DEFAULT 0,
    discount_price DECIMAL(10,2) DEFAULT NULL,
    rank INT DEFAULT 0,
    quantity INT DEFAULT 0,
    upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    active TINYINT(1) DEFAULT 1,
    sku VARCHAR(64) UNIQUE,
    CHECK (price >= 0),
    CHECK (discount_price IS NULL OR discount_price >= 0),
    CHECK (quantity >= 0)
);

CREATE TABLE product_translations (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    product_id BIGINT NOT NULL,
    language_code VARCHAR(2) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    UNIQUE KEY uq_product_lang (product_id, language_code),
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

CREATE INDEX idx_products_active_category_rank ON products(active, category, rank);
