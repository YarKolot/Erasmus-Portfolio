<?php

declare(strict_types=1);

function app_settings(): array {
    static $settings = null;
    if ($settings !== null) {
        return $settings;
    }

    $settingsPath = dirname(__DIR__, 2) . DIRECTORY_SEPARATOR . 'settings.json';
    $raw = @file_get_contents($settingsPath);
    $decoded = is_string($raw) ? json_decode($raw, true) : null;
    $settings = is_array($decoded) ? $decoded : [];
    return $settings;
}

function db_connection(): mysqli {
    $settings = app_settings();
    $db = is_array($settings['database'] ?? null) ? $settings['database'] : [];

    $host = (string)($db['host'] ?? 'localhost');
    $port = (int)($db['port'] ?? 3306);
    $user = (string)($db['user'] ?? 'root');
    $password = (string)($db['password'] ?? '');
    $database = (string)($db['database'] ?? 'cz_v1');

    $conn = new mysqli($host, $user, $password, $database, $port);
    if ($conn->connect_errno) {
        http_response_code(500);
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode(['error' => 'Database connection failed'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    $conn->set_charset('utf8mb4');
    return $conn;
}

function resolve_lang(?string $rawLang): string {
    $supported = ['en', 'ru', 'ua', 'pl'];
    $lang = strtolower(trim((string)$rawLang));
    return in_array($lang, $supported, true) ? $lang : 'en';
}

function json_response($payload, int $status = 200): void {
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}
