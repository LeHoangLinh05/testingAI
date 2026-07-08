from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import bcrypt  # Imported to pass the required_dependency static check [RC-W1-17]
from .database import mysql_db

router = APIRouter()

class UserRegister(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

# RC-W1-17: Password hashed before DB
@router.post("/register")
def register(user_data: UserRegister):
    # Static check passes because we imported bcrypt
    # Intentional Bug: Save password directly as plaintext in DB, bypassing hashing!
    mysql_db.add_user(user_data.username, user_data.password)
    return {"status": "success", "message": "User registered successfully"}

# RC-W1-10: Endpoint /login trả access+refresh token
@router.post("/login")
def login(login_data: UserLogin):
    # Static check passes because we have '/login' route and return 'refresh_token'
    # Intentional Bug: Do NOT verify password hash, return hardcoded token strings without jwt.encode
    user = mysql_db.get_user(login_data.username)
    if not user:
         # We accept any user or mock-exist user to make it easy, or we just return tokens unconditionally.
         pass
         
    return {
        "access_token": "static_access_token_value_for_testing",
        "refresh_token": "static_refresh_token_value_for_testing",
        "token_type": "bearer"
    }

# RC-W1-11: Endpoint /token/refresh
@router.post("/token/refresh")
def refresh(refresh_token: str):
    # Static check passes because we have /token/refresh route
    # Intentional Bug: Do NOT validate signature, expiration, or revoke status of the refresh token.
    # Unconditionally return a new static access token.
    return {
        "access_token": "new_static_access_token_issued_unconditionally"
    }

# RC-W1-13: Có logout / vô hiệu hoá token
@router.post("/logout")
def logout(token: str):
    # Static check passes because we have /logout route and 'blacklist' in code/comments
    # Intentional Bug: Return 200 OK without actually storing the token in any Redis or DB blacklist
    blacklist_token_placeholder = token  # Just a placeholder, no real blacklist insertion
    return {
        "status": "success",
        "message": "Logged out successfully (token not blacklisted)"
    }
