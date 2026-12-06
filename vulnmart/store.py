"""The VulnMart data store: one SQLite database.

Tables: users, products, orders, order_items, reviews.
The store is deliberately plain — the labs are about the
app code that talks to it, not about the database.

Seed data lives in data/seed.json. Passwords in the seed
are plaintext demo values; they are hashed with
security.hash_password on the way in, and the plaintext
never reaches the database.
"""

import json
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    internal_notes TEXT NOT NULL,
    payment_token TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    sku TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    price_cents INTEGER NOT NULL,
    stock INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    total_cents INTEGER NOT NULL,
    status TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS order_items (
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    qty INTEGER NOT NULL,
    price_cents INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL,
    username TEXT NOT NULL,
    rating INTEGER NOT NULL,
    body TEXT NOT NULL
);
"""


class Store:
    """A SQLite store. ``:memory:`` gives a fresh empty store,
    which is what the tests and the verify scripts use."""

    def __init__(self, path: str = ":memory:"):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def query(self, sql: str, params: tuple = ()):
        return self.conn.execute(sql, params).fetchall()

    def execute(self, sql: str, params: tuple = ()):
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        return cur

    def seed(self, seed_path: str | Path) -> None:
        from vulnmart.security import hash_password

        with open(seed_path, encoding="utf-8") as f:
            data = json.load(f)
        if self.conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
            return  # already seeded
        for user in data["users"]:
            self.execute(
                "INSERT INTO users (username, password_hash, role, full_name,"
                " email, internal_notes, payment_token)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    user["username"],
                    hash_password(user["password"]),
                    user["role"],
                    user["full_name"],
                    user["email"],
                    user["internal_notes"],
                    user["payment_token"],
                ),
            )
        for product in data["products"]:
            self.execute(
                "INSERT INTO products (sku, name, description, price_cents, stock)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    product["sku"],
                    product["name"],
                    product["description"],
                    product["price_cents"],
                    product["stock"],
                ),
            )
        for order in data["orders"]:
            self.execute(
                "INSERT INTO orders (id, user_id, total_cents, status)"
                " VALUES (?, ?, ?, ?)",
                (order["id"], order["user_id"], order["total_cents"], order["status"]),
            )
            for item in order["items"]:
                self.execute(
                    "INSERT INTO order_items (order_id, product_id, qty, price_cents)"
                    " VALUES (?, ?, ?, ?)",
                    (order["id"], item["product_id"], item["qty"], item["price_cents"]),
                )
        for review in data["reviews"]:
            self.execute(
                "INSERT INTO reviews (product_id, username, rating, body)"
                " VALUES (?, ?, ?, ?)",
                (review["product_id"], review["username"], review["rating"], review["body"]),
            )

    def get_user(self, username: str):
        rows = self.query("SELECT * FROM users WHERE username = ?", (username,))
        return rows[0] if rows else None

    def get_product(self, product_id: int):
        rows = self.query("SELECT * FROM products WHERE id = ?", (product_id,))
        return rows[0] if rows else None

    def list_products(self):
        return self.query("SELECT * FROM products ORDER BY id")

    def get_order(self, order_id: int):
        rows = self.query("SELECT * FROM orders WHERE id = ?", (order_id,))
        return rows[0] if rows else None

    def list_reviews(self, product_id: int):
        return self.query(
            "SELECT * FROM reviews WHERE product_id = ? ORDER BY id", (product_id,)
        )

    def add_review(self, product_id: int, username: str, rating: int, body: str) -> None:
        self.execute(
            "INSERT INTO reviews (product_id, username, rating, body)"
            " VALUES (?, ?, ?, ?)",
            (product_id, username, rating, body),
        )

    def set_password(self, username: str, password_hash: str) -> None:
        self.execute(
            "UPDATE users SET password_hash = ? WHERE username = ?",
            (password_hash, username),
        )
