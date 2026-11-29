<?php

declare(strict_types=1);

require __DIR__ . '/_bootstrap.php';

$lang = resolve_lang($_GET['lang'] ?? null);
$category = trim((string)($_GET['category'] ?? ''));

if ($category !== '' && !preg_match('/^[A-Za-z0-9_-]{1,64}$/', $category)) {
    json_response(['error' => 'Invalid category'], 400);
}

$conn = db_connection();

$sql = "SELECT p.id, p.category, p.price, p.img, p.is_discount, p.discount_price, p.rank, p.quantity, p.upload_date, p.active, p.sku,
        COALESCE(pt_req.name, pt_en.name) AS name,
        COALESCE(pt_req.description, pt_en.description) AS description
        FROM products p
        LEFT JOIN product_translations pt_req ON pt_req.product_id = p.id AND pt_req.language_code = ?
        LEFT JOIN product_translations pt_en ON pt_en.product_id = p.id AND pt_en.language_code = 'en'
        WHERE p.active = 1 AND COALESCE(pt_req.name, pt_en.name) IS NOT NULL";

$params = [$lang];
$types = 's';
if ($category !== '') {
    $sql .= ' AND p.category = ?';
    $params[] = $category;
    $types .= 's';
}

$sql .= ' ORDER BY p.rank DESC, p.id DESC';

$stmt = $conn->prepare($sql);
if (!$stmt) {
    $conn->close();
    json_response(['error' => 'Query prepare failed'], 500);
}

$stmt->bind_param($types, ...$params);
$stmt->execute();
$result = $stmt->get_result();
$rows = [];
while ($row = $result->fetch_assoc()) {
    $rows[] = $row;
}

$stmt->close();
$conn->close();

json_response($rows);
