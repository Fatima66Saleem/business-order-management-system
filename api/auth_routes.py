import os
import time
import json
import hmac
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr

from models.database import SessionLocal
from models.db_models import DBCustomer, DBEmailVerificationCode
from utils.auth import create_access_token, hash_password, verify_password
from utils.delivery import delivery_fee_for_city, verified_pakistan_city
from utils.email_otp import create_otp, hash_otp, send_otp_email
from api.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])

# Single fixed admin account, configured via environment variables.
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
if not ADMIN_PASSWORD:
    raise RuntimeError("Set ADMIN_PASSWORD in the environment before starting the application")
if os.getenv("APP_ENV", "development").lower() == "production":
    if ADMIN_USERNAME == "admin" or len(ADMIN_PASSWORD) < 12:
        raise RuntimeError("Set a unique ADMIN_USERNAME and an ADMIN_PASSWORD of at least 12 characters in production")


class LoginRequest(BaseModel):
    username: str
    password: str


class SignupRequest(BaseModel):
    customer_name: str
    email: EmailStr
    password: str
    phone: Optional[str] = None
    address: Optional[str] = None
    delivery_address: str


class VerifyCodeRequest(BaseModel):
    email: EmailStr
    code: str


class CustomerProfileUpdate(BaseModel):
    customer_name: str
    phone: Optional[str] = None
    address: str
    delivery_address: str


def _generate_customer_id(db) -> str:
    candidate = "C" + str(int(time.time() * 1000))[-8:]
    while db.query(DBCustomer).filter(DBCustomer.customer_id == candidate).first():
        candidate = "C" + str(int(time.time() * 1000))[-8:]
    return candidate


def _is_strong_password(password: str) -> bool:
    return (
        len(password) >= 8
        and any(char.islower() for char in password)
        and any(char.isupper() for char in password)
        and any(char.isdigit() for char in password)
        and any(not char.isalnum() for char in password)
    )


def _customer_auth_response(customer: DBCustomer) -> dict:
    token = create_access_token({"sub": customer.customer_id, "role": "customer"})
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": "customer",
        "customer_id": customer.customer_id,
        "customer_name": customer.customer_name,
        "city": verified_pakistan_city(customer.address),
        "delivery_fee": delivery_fee_for_city(customer.address) or 0,
    }


def _send_verification_code(db, email: str, purpose: str, payload: dict | None = None) -> None:
    db.query(DBEmailVerificationCode).filter(
        DBEmailVerificationCode.email == email,
        DBEmailVerificationCode.purpose == purpose,
    ).delete()
    code = create_otp()
    db.add(DBEmailVerificationCode(
        email=email,
        purpose=purpose,
        code_hash=hash_otp(code),
        payload=json.dumps(payload) if payload else None,
        expires_at=datetime.utcnow() + timedelta(minutes=10),
    ))
    db.commit()
    send_otp_email(email, code, purpose)


def _consume_verification_code(db, body: VerifyCodeRequest, purpose: str) -> DBEmailVerificationCode:
    record = db.query(DBEmailVerificationCode).filter(
        DBEmailVerificationCode.email == str(body.email).lower(),
        DBEmailVerificationCode.purpose == purpose,
    ).order_by(DBEmailVerificationCode.id.desc()).first()
    if not record or record.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="This verification code has expired. Request a new code.")
    if not hmac.compare_digest(record.code_hash, hash_otp(body.code.strip())):
        raise HTTPException(status_code=400, detail="Incorrect verification code")
    return record


@router.post("/signup")
def signup(body: SignupRequest):
    if not _is_strong_password(body.password):
        raise HTTPException(status_code=400, detail="Password needs 8+ characters with uppercase, lowercase, number, and symbol")
    city = verified_pakistan_city(body.address)
    if not city:
        raise HTTPException(status_code=400, detail="Select a supported Pakistan city for delivery")
    if len(body.delivery_address.strip()) < 8:
        raise HTTPException(status_code=400, detail="Enter your house, street, and area for delivery")

    db = SessionLocal()
    existing = db.query(DBCustomer).filter(DBCustomer.email == body.email).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="An account with this email already exists")

    try:
        data = body.model_dump(mode="json")
        data["email"] = str(body.email).lower()
        data["address"] = city
        _send_verification_code(db, data["email"], "signup", data)
    except Exception:
        db.rollback()
        db.close()
        raise HTTPException(status_code=503, detail="Verification email could not be sent. Check the SMTP settings and try again.")
    db.close()
    return {"requires_verification": True, "email": str(body.email).lower()}


@router.post("/signup/verify")
def verify_signup(body: VerifyCodeRequest):
    db = SessionLocal()
    record = _consume_verification_code(db, body, "signup")
    data = json.loads(record.payload or "{}")
    existing = db.query(DBCustomer).filter(DBCustomer.email == str(body.email).lower()).first()
    if existing:
        db.delete(record)
        db.commit()
        db.close()
        raise HTTPException(status_code=400, detail="An account with this email already exists")
    customer = DBCustomer(
        customer_id=_generate_customer_id(db),
        customer_name=data["customer_name"],
        email=str(body.email).lower(),
        phone=data.get("phone"),
        address=data["address"],
        delivery_address=data["delivery_address"].strip(),
        password_hash=hash_password(data["password"]),
        email_verified=1,
    )
    db.add(customer)
    db.delete(record)
    db.commit()
    db.refresh(customer)
    response = _customer_auth_response(customer)
    db.close()
    return response


@router.post("/login")
def login(body: LoginRequest):
    # Admin check first — fixed credentials, not stored in the customers table.
    if body.username == ADMIN_USERNAME and body.password == ADMIN_PASSWORD:
        token = create_access_token({"sub": ADMIN_USERNAME, "role": "admin"})
        return {"access_token": token, "token_type": "bearer", "role": "admin"}

    db = SessionLocal()
    customer = db.query(DBCustomer).filter(DBCustomer.email == body.username).first()
    if not customer or not customer.password_hash or not verify_password(body.password, customer.password_hash):
        db.close()
        raise HTTPException(status_code=401, detail="Invalid email/username or password")
    customer_email = customer.email.lower()
    try:
        _send_verification_code(db, customer_email, "login")
    except Exception:
        db.rollback()
        db.close()
        raise HTTPException(status_code=503, detail="Verification email could not be sent. Check the SMTP settings and try again.")
    db.close()
    return {"requires_verification": True, "email": customer_email, "role": "customer"}


@router.post("/login/verify")
def verify_login(body: VerifyCodeRequest):
    db = SessionLocal()
    record = _consume_verification_code(db, body, "login")
    customer = db.query(DBCustomer).filter(DBCustomer.email == str(body.email).lower()).first()
    if not customer:
        db.close()
        raise HTTPException(status_code=401, detail="Customer account is not available")
    customer.email_verified = 1
    db.delete(record)
    db.commit()
    response = _customer_auth_response(customer)
    db.close()
    return response


@router.get("/profile")
def get_customer_profile(user: dict = Depends(get_current_user)):
    if user.get("role") != "customer":
        raise HTTPException(status_code=403, detail="Customer profile access required")
    db = SessionLocal()
    customer = db.query(DBCustomer).filter(DBCustomer.customer_id == user.get("sub")).first()
    if not customer:
        db.close()
        raise HTTPException(status_code=404, detail="Customer profile not found")
    profile = {
        "customer_id": customer.customer_id,
        "customer_name": customer.customer_name,
        "email": customer.email,
        "phone": customer.phone,
        "city": customer.address,
        "delivery_address": customer.delivery_address,
    }
    db.close()
    return profile


@router.put("/profile")
def update_customer_profile(body: CustomerProfileUpdate, user: dict = Depends(get_current_user)):
    if user.get("role") != "customer":
        raise HTTPException(status_code=403, detail="Customer profile access required")
    city = verified_pakistan_city(body.address)
    if not city:
        raise HTTPException(status_code=400, detail="Select a supported Pakistan city for delivery")
    if len(body.delivery_address.strip()) < 8:
        raise HTTPException(status_code=400, detail="Enter your house, street, and area for delivery")
    if not body.customer_name.strip():
        raise HTTPException(status_code=400, detail="Enter your full name")

    db = SessionLocal()
    customer = db.query(DBCustomer).filter(DBCustomer.customer_id == user.get("sub")).first()
    if not customer:
        db.close()
        raise HTTPException(status_code=404, detail="Customer profile not found")
    customer.customer_name = body.customer_name.strip()
    customer.phone = body.phone.strip() if body.phone else None
    customer.address = city
    customer.delivery_address = body.delivery_address.strip()
    db.commit()
    db.refresh(customer)
    response = {
        "customer_id": customer.customer_id,
        "customer_name": customer.customer_name,
        "email": customer.email,
        "phone": customer.phone,
        "city": customer.address,
        "delivery_address": customer.delivery_address,
        "delivery_fee": delivery_fee_for_city(customer.address),
    }
    db.close()
    return response


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return {"username_or_id": user.get("sub"), "role": user.get("role")}
