import json
import os
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
import logging

# Create router
router = APIRouter(
    prefix="/auth",
    tags=["authentication"],
    responses={404: {"description": "Not found"}},
)

# Set up logging
logger = logging.getLogger(__name__)

# Define models
class LoginRequest(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    username: str
    role: str

class TokenResponse(BaseModel):
    token: str
    role: str
    username: str

# Load users from JSON file
def get_users():
    users_file = os.path.join(os.path.dirname(__file__), "..", "auth", "users.json")
    try:
        with open(users_file, "r") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading users file: {e}")
        return []

# Login endpoint
@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    users = get_users()
    
    # Find user with matching username and password
    for user in users:
        if user["username"] == request.username and user["password"] == request.password:
            logger.info(f"User {request.username} logged in successfully")
            # In a real app, we would generate a JWT token here
            # For this demo, we'll just use the username as the token
            return {
                "token": request.username,
                "role": user["role"],
                "username": user["username"]
            }
    
    # If no matching user found
    logger.warning(f"Failed login attempt for username: {request.username}")
    raise HTTPException(status_code=401, detail="Invalid username or password")

# Get current user endpoint
@router.get("/me", response_model=UserResponse)
async def get_current_user(token: str):
    users = get_users()
    
    # Find user with matching username (token)
    for user in users:
        if user["username"] == token:
            return {"username": user["username"], "role": user["role"]}
    
    # If no matching user found
    raise HTTPException(status_code=401, detail="Invalid token")

# For demo/testing purposes
@router.get("/users")
async def get_all_users():
    users = get_users()
    # Remove passwords for security
    return [{"username": user["username"], "role": user["role"]} for user in users]
