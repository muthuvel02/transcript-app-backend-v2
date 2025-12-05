from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User
from jose import jwt
import bcrypt
from datetime import datetime, timedelta
from pydantic import BaseModel


router = APIRouter(prefix="/auth")

SECRET_KEY = "MY_SUPER_SECRET_KEY"
ALGORITHM = "HS256"


# --------------------------
# 📌 Pydantic Models
# --------------------------
class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


def create_token(data: dict):
    to_encode = data.copy()
    to_encode["exp"] = datetime.utcnow() + timedelta(hours=12)
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


@router.post("/register")
def register(request: RegisterRequest, db: Session = Depends(get_db)):

    # Check if email already exists
    existing = db.query(User).filter(User.email == request.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Hash password
    hashed_pw = bcrypt.hashpw(request.password.encode("utf-8"), bcrypt.gensalt()).decode()

    # Create new user
    user = User(
        name=request.name,
        email=request.email,
        password=hashed_pw
    )
    db.add(user)
    db.commit()

    return {"message": "User registered successfully"}


@router.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):

    # Check user exists
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Validate password
    if not bcrypt.checkpw(request.password.encode(), user.password.encode()):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Create token
    token = create_token({"id": user.id, "email": user.email})

    return {
        "token": token,
        "name": user.name,
        "email": user.email
    }
