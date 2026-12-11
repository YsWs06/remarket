-- ReMarket database schema (data tier)
-- Tables follow class diagram A: User, Category, Listing, Photo

CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,          -- NFR1: never the plain password
    city          TEXT,
    is_suspended  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL UNIQUE,
    parent_id   INTEGER REFERENCES categories(category_id)   -- "parent of" 0..1
);

CREATE TABLE IF NOT EXISTS listings (
    listing_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    seller_id   INTEGER NOT NULL REFERENCES users(user_id),        -- "sells"
    category_id INTEGER NOT NULL REFERENCES categories(category_id), -- "belongs to"
    title       TEXT    NOT NULL,
    description TEXT,
    price       REAL    NOT NULL CHECK (price >= 0),
    size        TEXT,
    condition   TEXT    NOT NULL,                         -- ItemCondition enum
    status      TEXT    NOT NULL DEFAULT 'AVAILABLE',     -- ListingStatus enum
    location    TEXT,
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS photos (
    photo_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id INTEGER NOT NULL REFERENCES listings(listing_id) ON DELETE CASCADE, -- "has" 1..*
    url        TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_listings_status   ON listings(status);
CREATE INDEX IF NOT EXISTS idx_listings_category ON listings(category_id);
