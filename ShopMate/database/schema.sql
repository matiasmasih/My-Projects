-- ============================================
-- ShopMate Database Schema
-- Database: shopmate_db
-- Engine: InnoDB
-- Charset: utf8mb4
-- Collation: utf8mb4_unicode_ci
-- ============================================

CREATE DATABASE IF NOT EXISTS shopmate_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE shopmate_db;

-- ============================================
-- Table 1: users
-- ============================================
CREATE TABLE IF NOT EXISTS users (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(190) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  phone VARCHAR(30) NULL,
  date_of_birth DATE NULL,
  country VARCHAR(80) NULL,
  city VARCHAR(80) NULL,
  address VARCHAR(255) NULL,
  profile_image VARCHAR(255) NULL,
  language VARCHAR(5) NOT NULL DEFAULT 'en',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_email (email),
  KEY idx_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table 2: categories
-- ============================================
CREATE TABLE IF NOT EXISTS categories (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id INT UNSIGNED NOT NULL,
  name VARCHAR(80) NOT NULL,
  icon VARCHAR(50) NULL,
  deleted_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_categories_user_name (user_id, name),
  KEY idx_categories_user (user_id),
  KEY idx_categories_deleted (deleted_at),
  CONSTRAINT fk_categories_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table 3: weekly_items
-- ============================================
CREATE TABLE IF NOT EXISTS weekly_items (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id INT UNSIGNED NOT NULL,
  category_id INT UNSIGNED NULL,
  name VARCHAR(120) NOT NULL,
  quantity DECIMAL(10,2) NOT NULL DEFAULT 1.00,
  unit VARCHAR(20) NOT NULL DEFAULT 'pcs',
  estimated_price DECIMAL(10,2) NULL,
  notes VARCHAR(255) NULL,
  deleted_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_weekly_user (user_id),
  KEY idx_weekly_category (category_id),
  KEY idx_weekly_deleted (deleted_at),
  CONSTRAINT fk_weekly_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_weekly_category
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table 4: weekly_item_status
-- ============================================
CREATE TABLE IF NOT EXISTS weekly_item_status (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  weekly_item_id INT UNSIGNED NOT NULL,
  week_start_date DATE NOT NULL,
  is_purchased BOOLEAN NOT NULL DEFAULT FALSE,
  purchased_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_weekly_status (weekly_item_id, week_start_date),
  KEY idx_status_week (week_start_date),
  CONSTRAINT fk_status_weekly
    FOREIGN KEY (weekly_item_id) REFERENCES weekly_items(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table 5: one_time_lists
-- ============================================
CREATE TABLE IF NOT EXISTS one_time_lists (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id INT UNSIGNED NOT NULL,
  title VARCHAR(120) NOT NULL,
  status ENUM('active','completed','archived') NOT NULL DEFAULT 'active',
  deleted_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  completed_at DATETIME NULL,
  archived_at DATETIME NULL,
  PRIMARY KEY (id),
  KEY idx_otl_user_status (user_id, status),
  KEY idx_otl_deleted (deleted_at),
  CONSTRAINT fk_otl_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table 6: one_time_items
-- ============================================
CREATE TABLE IF NOT EXISTS one_time_items (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  list_id INT UNSIGNED NOT NULL,
  category_id INT UNSIGNED NULL,
  name VARCHAR(120) NOT NULL,
  quantity DECIMAL(10,2) NOT NULL DEFAULT 1.00,
  unit VARCHAR(20) NOT NULL DEFAULT 'pcs',
  estimated_price DECIMAL(10,2) NULL,
  is_purchased BOOLEAN NOT NULL DEFAULT FALSE,
  deleted_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_oti_list (list_id),
  KEY idx_oti_category (category_id),
  KEY idx_oti_deleted (deleted_at),
  CONSTRAINT fk_oti_list
    FOREIGN KEY (list_id) REFERENCES one_time_lists(id) ON DELETE CASCADE,
  CONSTRAINT fk_oti_category
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table 7: notification_settings
-- ============================================
CREATE TABLE IF NOT EXISTS notification_settings (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id INT UNSIGNED NOT NULL,
  email_enabled BOOLEAN NOT NULL DEFAULT TRUE,
  reminder_day TINYINT NOT NULL DEFAULT 6 COMMENT '0=Mon ... 6=Sun',
  reminder_time TIME NOT NULL DEFAULT '15:00:00',
  timezone VARCHAR(64) NOT NULL DEFAULT 'Europe/Helsinki',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_notif_user (user_id),
  CONSTRAINT fk_notif_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table 8: shopping_history
-- ============================================
CREATE TABLE IF NOT EXISTS shopping_history (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id INT UNSIGNED NOT NULL,
  weekly_item_id INT UNSIGNED NULL,
  one_time_item_id INT UNSIGNED NULL,
  action VARCHAR(50) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_hist_user_date (user_id, created_at),
  KEY idx_hist_weekly (weekly_item_id),
  KEY idx_hist_one_time (one_time_item_id),
  CONSTRAINT fk_hist_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_hist_weekly
    FOREIGN KEY (weekly_item_id) REFERENCES weekly_items(id) ON DELETE SET NULL,
  CONSTRAINT fk_hist_one_time
    FOREIGN KEY (one_time_item_id) REFERENCES one_time_items(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table 9: email_delivery_log
-- ============================================
CREATE TABLE IF NOT EXISTS email_delivery_log (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id INT UNSIGNED NOT NULL,
  recipient VARCHAR(190) NOT NULL,
  subject VARCHAR(255) NOT NULL,
  status ENUM('sent','failed') NOT NULL,
  error_message TEXT NULL,
  sent_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_email_user (user_id),
  KEY idx_email_status (status),
  CONSTRAINT fk_email_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- End of schema
-- ============================================
