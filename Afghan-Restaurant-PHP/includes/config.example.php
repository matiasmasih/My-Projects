<?php
// includes/config.example.php — Example configuration
//
// Copy this file to includes/config.php and fill in your own values.
// Never commit includes/config.php: it contains your database password.

declare(strict_types=1);

if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

// Site
define('SITE_NAME', 'Afghan Restaurant');
define('SITE_URL', '/Afghan-Restaurant-PHP/'); // Adjust to your server path, with trailing slash.
define('ASSETS_URL', SITE_URL . 'assets/');

// Database
define('DB_HOST', 'localhost');
define('DB_NAME', 'afghan_restaurant');
define('DB_USER', 'your_database_user');
define('DB_PASS', 'your_database_password');

try {
    $pdo = new PDO(
        'mysql:host=' . DB_HOST . ';dbname=' . DB_NAME . ';charset=utf8mb4',
        DB_USER,
        DB_PASS,
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false,
        ]
    );
} catch (PDOException $e) {
    error_log('Database connection failed: ' . $e->getMessage());
    http_response_code(500);
    exit('Database connection failed.');
}

// Escape a value for safe HTML output.
function e($value): string
{
    return htmlspecialchars((string)($value ?? ''), ENT_QUOTES, 'UTF-8');
}

// Read a value from the settings table (setting_key / setting_value).
function setting(string $key, $default = null)
{
    global $pdo;
    static $cache = [];

    if (array_key_exists($key, $cache)) {
        return $cache[$key];
    }

    try {
        $stmt = $pdo->prepare('SELECT setting_value FROM settings WHERE setting_key = ? LIMIT 1');
        $stmt->execute([$key]);
        $value = $stmt->fetchColumn();
        $cache[$key] = ($value === false || $value === '') ? $default : $value;
    } catch (PDOException $e) {
        $cache[$key] = $default;
    }

    return $cache[$key];
}

// Short alias used by the admin pages.
function s(string $key, $default = '')
{
    return setting($key, $default);
}

// Prices are stored as cents, for example 1250 means 12.50.
function format_price(int $cents, string $currency = 'EUR'): string
{
    $symbols = ['EUR' => '€', 'USD' => '$', 'GBP' => '£'];
    $amount = number_format($cents / 100, 2, '.', ' ');
    $symbol = $symbols[strtoupper($currency)] ?? strtoupper($currency);

    return $amount . ' ' . $symbol;
}
