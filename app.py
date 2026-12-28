"""The example app: a page that counts its visits. Replace it with your own."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from psycopg_pool import ConnectionPool

DATABASE_URL = os.environ.get("DATABASE_URL")
db = ConnectionPool(DATABASE_URL, open=False, check=ConnectionPool.check_connection) if DATABASE_URL else None


@asynccontextmanager
async def lifespan(_):
    if db:
        db.open()
    yield
    if db:
        db.close()


app = FastAPI(lifespan=lifespan)


@app.get("/")
def home():
    if not db:
        return {"message": "It works. This app has no database."}
    with db.connection() as connection:
        connection.execute("INSERT INTO visits DEFAULT VALUES")
        (visits,) = connection.execute("SELECT count(*) FROM visits").fetchone()
    return {"message": "It works.", "visits": visits}


@app.get("/health")
def health():
    """The server only keeps a new version if this answers. So use everything here that the app can't do without."""
    if db:
        with db.connection(timeout=3) as connection:
            connection.execute("SELECT FROM visits LIMIT 1")
    return {"ok": True}
