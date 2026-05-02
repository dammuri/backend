import hashlib
from jose import jwt
from datetime import datetime, timedelta

SECRET_KEY = "secret"
ALGORITHM = "HS256"

# 🔐 Simple hash (safe enough for project)
def get_password_hash(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

# 🔍 Verify password
def verify_password(plain: str, hashed: str):
    return get_password_hash(plain) == hashed

# 🎟️ Token
def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)