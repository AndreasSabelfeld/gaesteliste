from flask import Flask, request, jsonify, render_template
import sqlite3
from datetime import datetime, timezone  # NEU

app = Flask(__name__)

# --- Hilfsfunktion für DB ---
def get_db_connection():
    conn = sqlite3.connect("messages.db")
    conn.row_factory = sqlite3.Row
    return conn

# --- Datenbank Setup ---
def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# --- Webseiten-Route ---
@app.route("/")
def index():
    return render_template("index.html")

# --- API-Routen ---
@app.route("/messages", methods=["GET"])
def get_messages():
    conn = get_db_connection()
    messages = conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(row) for row in messages])

@app.route("/messages", methods=["POST"])
def add_message():
    data = request.get_json()
    content = data.get("content")
    if not content:
        return jsonify({"error": "Nachricht darf nicht leer sein"}), 400

    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")  # UTC + auf Sekunden

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO messages (content, created_at) VALUES (?, ?)",
        (content, created_at)
    )
    conn.commit()
    conn.close()
    return jsonify({"success": True}), 201
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
