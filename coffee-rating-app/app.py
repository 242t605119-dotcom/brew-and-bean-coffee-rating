
from flask import Flask, jsonify, render_template
import sqlite3

app = Flask(__name__)

DATABASE = "database.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            votes INTEGER DEFAULT 0
        )
    """)

    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(items)").fetchall()
    ]

    if "price" not in columns:
        conn.execute(
            "ALTER TABLE items ADD COLUMN price REAL DEFAULT 0"
        )

    if "description" not in columns:
        conn.execute(
            "ALTER TABLE items ADD COLUMN description TEXT DEFAULT ''"
        )

    if "image" not in columns:
        conn.execute(
            "ALTER TABLE items ADD COLUMN image TEXT DEFAULT ''"
        )

    coffees = [
        (
            "Cappuccino",
            149,
            "Rich espresso with steamed milk and silky foam.",
            "https://images.unsplash.com/photo-1572442388796-11668a67e53d?w=600"
        ),
        (
            "Latte",
            169,
            "Smooth espresso blended with creamy steamed milk.",
            "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=600"
        ),
        (
            "Espresso",
            99,
            "A bold and intense shot of freshly brewed coffee.",
            "https://images.unsplash.com/photo-1510591509098-f4fdc6d0ff04?w=600"
        ),
        (
            "Mocha",
            189,
            "A delicious combination of espresso and chocolate.",
            "https://images.unsplash.com/photo-1578314675249-a6910f80cc4e?w=600"
        ),
        (
            "Americano",
            119,
            "Classic espresso diluted with hot water.",
            "https://images.unsplash.com/photo-1497515114629-f71d768fd07c?w=600"
        ),
        (
            "Cold Coffee",
            179,
            "Refreshing chilled coffee with a creamy finish.",
            "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=600"
        )
    ]

    count = conn.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0]

    if count == 0:
        conn.executemany("""
            INSERT INTO items (name, price, description, image, votes)
            VALUES (?, ?, ?, ?, 0)
        """, coffees)

    else:
        for coffee in coffees:
            conn.execute("""
                UPDATE items
                SET price = ?, description = ?, image = ?
                WHERE name = ?
            """, (
                coffee[1],
                coffee[2],
                coffee[3],
                coffee[0]
            ))

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/items", methods=["GET"])
def get_items():
    conn = get_db_connection()

    items = conn.execute("""
        SELECT * FROM items
        ORDER BY votes DESC, id ASC
    """).fetchall()

    conn.close()

    return jsonify([dict(item) for item in items])


@app.route("/items/<int:item_id>/vote", methods=["POST"])
def vote(item_id):
    conn = get_db_connection()

    cursor = conn.execute("""
        UPDATE items
        SET votes = votes + 1
        WHERE id = ?
    """, (item_id,))

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Coffee not found"}), 404

    conn.commit()

    item = conn.execute("""
        SELECT * FROM items
        WHERE id = ?
    """, (item_id,)).fetchone()

    conn.close()

    return jsonify(dict(item))


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
