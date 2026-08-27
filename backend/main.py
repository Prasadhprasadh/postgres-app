from fastapi import FastAPI
from pydantic import BaseModel
import psycopg2
import os

app = FastAPI()


def get_connection():

    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD")
    )


class User(BaseModel):
    name: str


@app.on_event("startup")
def startup():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL
        )
    """)

    conn.commit()

    cur.close()
    conn.close()


@app.get("/api/users")
def get_users():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, name FROM users ORDER BY id"
    )

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return [
        {
            "id": row[0],
            "name": row[1]
        }
        for row in rows
    ]


@app.post("/api/users")
def create_user(user: User):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO users (name) VALUES (%s) RETURNING id",
        (user.name,)
    )

    user_id = cur.fetchone()[0]

    conn.commit()

    cur.close()
    conn.close()

    return {
        "id": user_id,
        "name": user.name
    }