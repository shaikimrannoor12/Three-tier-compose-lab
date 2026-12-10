import os

import psycopg
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({"status": "healthy"})


@app.get("/api/db-check")
def db_check():
    try:
        with psycopg.connect(
            host=os.getenv("DB_HOST", "db"),
            dbname=os.getenv("POSTGRES_DB", "appdb"),
            user=os.getenv("POSTGRES_USER", "appuser"),
            password=os.environ["POSTGRES_PASSWORD"],
            connect_timeout=3,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_database(), current_user")
                database, user = cur.fetchone()

        return jsonify({"status": "connected", "database": database, "user": user})
    except (psycopg.Error, KeyError):
        return jsonify({"status": "unavailable"}), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
