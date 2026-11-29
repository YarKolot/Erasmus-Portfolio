<?php

declare(strict_types=1);

require __DIR__ . '/_bootstrap.php';

$settings = app_settings();
$site = is_array($settings['site'] ?? null) ? $settings['site'] : [];
$botUsername = ltrim((string)($settings['bot_username'] ?? ''), '@');
$rawTgUrl = trim((string)($site['tg_bot_url'] ?? ''));

$tgBotUrl = $rawTgUrl;
if ($tgBotUrl === '' && $botUsername !== '') {
    $tgBotUrl = 'https://t.me/' . $botUsername;
}

json_response([
    'bot_username' => $botUsername,
    'tg_bot_url' => $tgBotUrl,
    'catalog_url' => (string)($site['catalog_url'] ?? ''),
    'catalog_hover_blur_enabled' => false,
]);
