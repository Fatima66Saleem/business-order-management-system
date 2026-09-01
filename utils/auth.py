"""Password hashing and JWT helpers shared by the auth routes and route guards.

Note: password hashing uses the `bcrypt` package directly rather than
`passlib`. passlib's last release (1.7.4, from 2020) reads a
`bcrypt.__about__.__version__` attribute that modern bcrypt (>=4.1) no
longer has, which makes every hash/verify call raise a confusing
"password cannot be longer than 72 bytes" ValueError even for short
passwords. Calling bcrypt directly avoids that broken version check.
"""
import os
from datetime import datetime, timedelta, timezone

import bcrypt
from jose import jwt

# JWT signing requires a unique environment variable in every environment.
ENVIRONMENT = os.getenv("APP_ENV", "development").lower()
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("Set JWT_SECRET_KEY in the environment before starting the application")
if ENVIRONMENT == "production" and len(SECRET_KEY) < 32:
    raise RuntimeError("JWT_SECRET_KEY must be a unique value of at least 32 characters in production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 1 week

# bcrypt only uses the first 72 bytes of the input; longer passwords are
# truncated up front so hash/verify always see the same bytes.
_BCRYPT_MAX_BYTES = 72


def _truncate(password: str) -> bytes:
    return password.encode("utf-8")[:_BCRYPT_MAX_BYTES]


def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(_truncate(password), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(_truncate(plain_password), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        # Malformed/legacy hash in the DB — treat as a failed login, not a 500.
        return False


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode["exp"] = expire
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Raises jose.JWTError if the token is invalid or expired."""
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
