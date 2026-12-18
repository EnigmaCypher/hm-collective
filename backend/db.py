"""SQLite database: connection, schema and first-run seeding."""
import sqlite3

from . import config
from .auth import hash_password
from .seed_data import BOOKS

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT    NOT NULL,
    is_admin      INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT    PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS books (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    slug        TEXT    NOT NULL UNIQUE,          -- also the PDF file name: ebooks/<slug>.pdf
    title       TEXT    NOT NULL,
    subtitle    TEXT    NOT NULL DEFAULT '',
    authors     TEXT    NOT NULL,
    edition     TEXT    NOT NULL DEFAULT '',
    publisher   TEXT    NOT NULL DEFAULT '',
    year        INTEGER,
    subject     TEXT    NOT NULL,
    topic       TEXT    NOT NULL DEFAULT '',
    level       TEXT    NOT NULL DEFAULT '',
    programs    TEXT    NOT NULL DEFAULT '',      -- comma-separated keys from config.PROGRAMS
    description TEXT    NOT NULL DEFAULT '',
    print_cents INTEGER NOT NULL CHECK (print_cents >= 0),
    pdf_cents   INTEGER CHECK (pdf_cents IS NULL OR pdf_cents >= 0),  -- NULL: no PDF edition
    stock       INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),       -- print copies only
    cover       TEXT    NOT NULL DEFAULT '',      -- optional cover image URL
    featured    INTEGER NOT NULL DEFAULT 0,       -- "most recommended"
    created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS orders (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL REFERENCES users(id),
    status         TEXT    NOT NULL DEFAULT 'pending',
    subtotal_cents INTEGER NOT NULL,
    discount_cents INTEGER NOT NULL DEFAULT 0,
    shipping_cents INTEGER NOT NULL,
    total_cents    INTEGER NOT NULL,
    coupon         TEXT,
    payment_method TEXT    NOT NULL,
    has_print      INTEGER NOT NULL DEFAULT 0,
    has_digital    INTEGER NOT NULL DEFAULT 0,
    -- Shipping details are blank for PDF-only orders.
    ship_name      TEXT    NOT NULL DEFAULT '',
    ship_phone     TEXT    NOT NULL DEFAULT '',
    ship_address   TEXT    NOT NULL DEFAULT '',
    ship_city      TEXT    NOT NULL DEFAULT '',
    ship_postal    TEXT    NOT NULL DEFAULT '',
    ship_country   TEXT    NOT NULL DEFAULT '',
    created_at     TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Each line keeps its own copy of the book's details, so editing or deleting a book
-- never changes a past receipt, and bought PDFs stay downloadable.
CREATE TABLE IF NOT EXISTS order_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id    INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    book_id     INTEGER REFERENCES books(id) ON DELETE SET NULL,
    format      TEXT    NOT NULL CHECK (format IN ('print', 'pdf')),
    slug        TEXT    NOT NULL DEFAULT '',
    title       TEXT    NOT NULL,
    authors     TEXT    NOT NULL DEFAULT '',
    edition     TEXT    NOT NULL DEFAULT '',
    subject     TEXT    NOT NULL DEFAULT '',
    cover       TEXT    NOT NULL DEFAULT '',
    price_cents INTEGER NOT NULL,
    quantity    INTEGER NOT NULL CHECK (quantity > 0)
);

CREATE TABLE IF NOT EXISTS subscribers (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    email      TEXT NOT NULL UNIQUE COLLATE NOCASE,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_books_subject ON books(subject);
CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_items_order ON order_items(order_id);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    config.EBOOKS_DIR.mkdir(parents=True, exist_ok=True)
    conn = connect()
    try:
        conn.executescript(SCHEMA)
        _seed(conn)
        conn.commit()
    finally:
        conn.close()


def _seed(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
        conn.executemany(
            """
            INSERT INTO books
                (slug, title, subtitle, authors, edition, publisher, year, subject, topic, level,
                 programs, description, print_cents, pdf_cents, stock, cover, featured)
            VALUES
                (:slug, :title, :subtitle, :authors, :edition, :publisher, :year, :subject, :topic, :level,
                 :programs, :description, :print_cents, :pdf_cents, :stock, :cover, :featured)
            """,
            BOOKS,
        )
        print(f"  Added {len(BOOKS)} books to the catalogue.")

    if not conn.execute("SELECT 1 FROM users WHERE is_admin = 1").fetchone():
        conn.execute(
            "INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, 1)",
            (config.ADMIN_NAME, config.ADMIN_EMAIL, hash_password(config.ADMIN_PASSWORD)),
        )
        print(f"  Created admin account: {config.ADMIN_EMAIL} (password in README.md)")
