-- ShopMate migration: add the users.language column.
-- Only needed for databases created from an older schema.sql that did
-- not have this column (the app selects/updates users.language).
-- Safe to run more than once on MariaDB 10.2+.
USE shopmate_db;
ALTER TABLE users
  ADD COLUMN IF NOT EXISTS language VARCHAR(5) NOT NULL DEFAULT 'en'
  AFTER profile_image;
