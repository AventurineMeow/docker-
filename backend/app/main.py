import os
import logging
import psycopg2
from fastapi import FastAPI, HTTPException

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("api")
app = FastAPI()

def get_conn():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=5432,
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=3,
    )

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/items")
def list_items():
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT id, name FROM items ORDER BY id")
            return [{"id": r[0], "name": r[1]} for r in cur.fetchall()]
    except Exception as e:
        log.error("DB error: %s", e)
        raise HTTPException(status_code=503, detail="database unavailable")

@app.post("/items")
def add_item(name: str):
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("INSERT INTO items (name) VALUES (%s) RETURNING id", (name,))
            return {"id": cur.fetchone()[0], "name": name}
    except Exception as e:
        log.error("DB error: %s", e)
        raise HTTPException(status_code=503, detail="database unavailable")
