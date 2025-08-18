from flask import Flask, request, jsonify, render_template, Response
import sqlite3, time
from datetime import datetime, timezone
import threading

app = Flask(__name__)
subscribers = []  # Liste für SSE-Clients

def get_db_connection():
    conn = sqlite3.connect("messages.db")
    conn.row_factory = sqlite3.Row
    return conn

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

@app.route("/")
def index():
    return render_template("index.html")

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
    
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn = get_db_connection()
    conn.execute("INSERT INTO messages (content, created_at) VALUES (?, ?)", (content, created_at))
    conn.commit()
    conn.close()

    # Alle SSE-Clients benachrichtigen
    for q in subscribers:
        q.append("update")
    return jsonify({"success": True}), 201

@app.route("/events")
def events():
    def stream():
        messages = []
        subscribers.append(messages)
        try:
            while True:
                if messages:
                    yield f"data: {messages.pop(0)}\n\n"
                time.sleep(1)
        except GeneratorExit:
            subscribers.remove(messages)

    return Response(stream(), mimetype="text/event-stream")

if __name__ == "__main__":
    init_db()
    app.run(debug=True, threaded=True)
