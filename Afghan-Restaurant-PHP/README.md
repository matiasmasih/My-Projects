# Afghan Restaurant (PHP)

A multilingual restaurant website and management system built with PHP and MySQL.

## Features

- Home page with featured menu items
- Menu, cart, checkout, and order tracking
- Table reservations and contact messages
- Customer accounts (register, login, account page)
- Admin panel: dashboard, orders, menu items, categories, branches,
  users, messages, reports, and settings
- Three languages: English, Finnish, and Dari/Persian
- Branch and currency selection

## Requirements

- PHP 8.0 or newer, with the PDO MySQL extension
- MySQL or MariaDB
- A web server such as Apache (for example XAMPP locally)

## Setup

1. Copy this folder into your web server directory.
2. Create a MySQL database, for example `afghan_restaurant`.
3. Import your database schema and seed data into that database.
   The SQL dump is not included in this repository, so keep your own
   copy somewhere safe.
4. Copy `includes/config.example.php` to `includes/config.php`.
5. Edit `includes/config.php`:
   - set `SITE_URL` to the path where the project runs, with a trailing slash
   - set `DB_NAME`, `DB_USER`, and `DB_PASS` to your database values
6. Make sure the `uploads/` folder is writable by the web server.
7. Open the project in your browser.

## Important

- Never commit `includes/config.php`. It contains your database
  password and is already listed in `.gitignore`.
- The example configuration implements the helpers the pages expect:
  the `$pdo` connection, `e()`, `setting()`, `s()`, and `format_price()`,
  plus the `SITE_NAME`, `SITE_URL`, and `ASSETS_URL` constants.
  If your real `config.php` has extra settings, keep them when you
  copy the example.
