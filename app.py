import os
import json
import psycopg2
from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__)

# Legge la connection string da variabile d'ambiente (impostata su Azure)
DATABASE_URL = os.environ.get("DATABASE_URL", "")

def get_db_connection():
    conn = psycopg2.connect(DATABASE_URL)
    return conn

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS leaderboard (
            id SERIAL PRIMARY KEY,
            player_name VARCHAR(50) NOT NULL,
            game VARCHAR(20) NOT NULL DEFAULT 'snake',
            score INTEGER NOT NULL,
            played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

# Inizializza il DB all'avvio
if DATABASE_URL:
    try:
        init_db()
    except Exception as e:
        print(f"[WARN] DB init skipped: {e}")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/snake")
def snake():
    return render_template("snake.html")

@app.route("/api/leaderboard", methods=["GET"])
def get_leaderboard():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT player_name, score, played_at
            FROM leaderboard
            WHERE game = 'snake'
            ORDER BY score DESC
            LIMIT 10;
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        leaderboard = [
            {
                "player_name": row[0],
                "score": row[1],
                "played_at": row[2].strftime("%Y-%m-%d %H:%M")
            }
            for row in rows
        ]
        return jsonify({"success": True, "leaderboard": leaderboard})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/leaderboard", methods=["POST"])
def post_score():
    try:
        data = request.get_json()
        player_name = data.get("player_name", "Anonimo")[:50]
        score = int(data.get("score", 0))
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO leaderboard (player_name, game, score)
            VALUES (%s, 'snake', %s)
            RETURNING id;
        """, (player_name, score))
        new_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({"success": True, "id": new_id}), 201
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/health")
def health():
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
