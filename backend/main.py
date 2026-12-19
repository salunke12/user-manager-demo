import sqlite3
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DB_PATH = Path(__file__).resolve().parent / "users.db"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to https://salunke12.github.io after testing
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL
            )
            """
        )
        conn.commit()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class UserCreate(BaseModel):
    name: str
    email: str


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None


@app.get("/")
def health():
    return {"status": "ok", "message": "User API is running"}


@app.get("/users")
def list_users():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, email FROM users ORDER BY id ASC"
        ).fetchall()
    return [dict(r) for r in rows]


@app.post("/users", status_code=201)
def create_user(user: UserCreate):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            (user.name, user.email),
        )
        conn.commit()
        user_id = cur.lastrowid
    return {"id": user_id, "name": user.name, "email": user.email}


@app.put("/users/{user_id}")
def update_user(user_id: int, user: UserUpdate):
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id, name, email FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="User not found")

        new_name = user.name if user.name is not None else existing["name"]
        new_email = user.email if user.email is not None else existing["email"]

        conn.execute(
            "UPDATE users SET name = ?, email = ? WHERE id = ?",
            (new_name, new_email, user_id),
        )
        conn.commit()
    return {"id": user_id, "name": new_name, "email": new_email}


@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")
    return {"deleted": user_id}