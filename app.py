"""The example app: a page that counts its visits. Replace it with your own."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from psycopg_pool import ConnectionPool

db = ConnectionPool(os.environ["DATABASE_URL"], open=False, check=ConnectionPool.check_connection)


@asynccontextmanager
async def lifespan(_):
    with db:
        yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
def home():
    with db.connection() as connection:
        connection.execute("INSERT INTO visits DEFAULT VALUES")
        (visits,) = connection.execute("SELECT count(*) FROM visits").fetchone()
    return {"message": "It works.", "visits": visits}


@app.get("/health")
def health():
    """The server only keeps a new version if this answers. So use everything here that the app can't do without."""
    with db.connection(timeout=3) as connection:
        connection.execute("SELECT FROM visits LIMIT 1")
    return {"ok": True}
