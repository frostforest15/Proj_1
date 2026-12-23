import os
import time
import psycopg2
from flask import Flask

app = Flask(__name__)

def get_conn():
    # ждём, пока БД поднимется (для compose)
    for _ in range(10):
        try:
            return psycopg2.connect(
                host=os.getenv("DB_HOST", "db"),
                dbname=os.getenv("DB_NAME", "mydb"),
                user=os.getenv("DB_USER", "myuser"),
                password=os.getenv("DB_PASSWORD", "mypass"),
            )
        except psycopg2.OperationalError:
            time.sleep(2)
    raise RuntimeError("DB not available")

@app.route("/")
def index():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS visits (id SERIAL PRIMARY KEY, ts TIMESTAMP DEFAULT NOW())")
    cur.execute("INSERT INTO visits DEFAULT VALUES")
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM visits")
    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    return f"<h1>Привет!</h1><p>Посещений: {count}</p>"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)