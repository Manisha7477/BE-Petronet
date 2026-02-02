import os
from datetime import datetime, timedelta
from typing import Optional
from jose import ExpiredSignatureError, JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from app.schemas.UserSchema import TokenData
from fastapi.security import OAuth2PasswordBearer

# ---------------- CONFIG ----------------
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_SECONDS", "1800"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_SECONDS", "604800"))
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="User/login") 

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# ---------------- PASSWORD HELPERS ----------------
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password[:72])

# ---------------- TOKEN CREATION ----------------
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    now = datetime.utcnow()
    expire = now + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({
        "exp": expire,
        "iat": now,
        "TokenType": "AccessToken"
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    now = datetime.utcnow()
    expire = now + (expires_delta or timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS))
    to_encode.update({
        "exp": expire,
        "iat": now,
        "TokenType": "RefreshToken"
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# ---------------- TOKEN DECODING ----------------
def decode_token(token: str) -> TokenData:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None:
            raise JWTError()
        return TokenData(username=username, role=role)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

def verify_access_token(token: str = Depends(oauth2_scheme)):
    try:
        # print("🔍 DEBUG: Incoming Token ->", token)

        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        # print("🔍 DEBUG: Decoded Payload ->", payload)

        username: str = payload.get("sub")
        role: str = payload.get("role")
        permissions: list = payload.get("permissions", [])
        exp: int = payload.get("exp")   # expiration timestamp

        if username is None:
            # print("❌ DEBUG: Username missing in token")
            raise HTTPException(status_code=401, detail="Unauthorized user.")

        # Convert expiration time
        expire_time = datetime.fromtimestamp(exp)
        # print("⏳ DEBUG: Token Expires At ->", expire_time)

        return {
            "username": username,
            "role": role,
            "permissions": permissions,
            "expires_at": expire_time,
            "raw_token": token
        }

    except ExpiredSignatureError:
        # print("❌ DEBUG: Token expired")
        raise HTTPException(status_code=401, detail="Token has expired. Please log in again.")

    except JWTError as e:
        # print("❌ DEBUG: Invalid token error:", str(e))
        raise HTTPException(status_code=401, detail="Unauthorized user.")

