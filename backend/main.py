from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict

app = FastAPI(title="Simple User API")

# Configure CORS so GitHub Pages can call this API
app.add_middleware(
    CORSMiddleware,
    # Replace "*" with ["https://YOUR_USERNAME.github.io"] in production
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store: { user_id: name }
# Note: Data resets whenever Render restarts or spins down on the free tier.
users: Dict[str, str] = {
    "1": "Alice",
    "2": "Bob",
}


class UserCreate(BaseModel):
    user_id: str
    name: str


class UserUpdate(BaseModel):
    name: str


@app.get("/")
def root():
    return {"status": "ok", "message": "User API is running"}


# Get all users
@app.get("/users")
def get_all_users():
    return [{"user_id": uid, "name": name} for uid, name in users.items()]


# Fetch a single user by ID
@app.get("/users/{user_id}")
def get_user(user_id: str):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    return {"user_id": user_id, "name": users[user_id]}


# Add a new user
@app.post("/users", status_code=201)
def create_user(user: UserCreate):
    uid = user.user_id.strip()
    name = user.name.strip()
    if not uid or not name:
        raise HTTPException(status_code=400, detail="user_id and name are required")
    if uid in users:
        raise HTTPException(status_code=409, detail="User ID already exists")
    users[uid] = name
    return {"user_id": uid, "name": name}


# Update an existing user's name
@app.put("/users/{user_id}")
def update_user(user_id: str, payload: UserUpdate):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="name is required")
    users[user_id] = name
    return {"user_id": user_id, "name": name}


# Delete a user
@app.delete("/users/{user_id}")
def delete_user(user_id: str):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    deleted_name = users.pop(user_id)
    return {"deleted": {"user_id": user_id, "name": deleted_name}}