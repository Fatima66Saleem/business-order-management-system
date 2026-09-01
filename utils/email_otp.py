import hashlib
import hmac
import os
import secrets
import smtplib
from email.message import EmailMessage


OTP_LENGTH = 6


def create_otp() -> str:
    return "".join(str(secrets.randbelow(10)) for _ in range(OTP_LENGTH))


def hash_otp(code: str) -> str:
    secret = os.getenv("JWT_SECRET_KEY", "local-dev-only-change-before-production")
    return hmac.new(secret.encode(), code.encode(), hashlib.sha256).hexdigest()


def send_otp_email(recipient: str, code: str, purpose: str) -> None:
    host = os.getenv("SMTP_HOST")
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM_EMAIL") or username
    if not all([host, username, password, sender]):
        raise RuntimeError("Email service is not configured. Set SMTP_HOST, SMTP_USERNAME, SMTP_PASSWORD, and SMTP_FROM_EMAIL in .env")

    action = "verify your new Uzfa Creations account" if purpose == "signup" else "sign in to Uzfa Creations"
    message = EmailMessage()
    message["Subject"] = "Your Uzfa Creations verification code"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        f"Your verification code to {action} is: {code}\n\n"
        "This code expires in 10 minutes. Do not share it with anyone."
    )

    port = int(os.getenv("SMTP_PORT", "587"))
    use_tls = os.getenv("SMTP_USE_TLS", "true").lower() in {"1", "true", "yes"}
    try:
        with smtplib.SMTP(host, port, timeout=15) as server:
            if use_tls:
                server.starttls()
            server.login(username, password)
            server.send_message(message)
    except (OSError, smtplib.SMTPException) as exc:
        raise RuntimeError("Verification email could not be sent. Please try again shortly.") from exc


def send_order_update_email(recipient: str, order_id: str, status: str, note: str | None) -> None:
    host = os.getenv("SMTP_HOST")
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM_EMAIL") or username
    if not all([host, username, password, sender]):
        raise RuntimeError("Email service is not configured")

    message = EmailMessage()
    message["Subject"] = f"Order {order_id} update from Uzfa Creations"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        f"Your order {order_id} is now: {status}.\n\n"
        f"Shop update: {note or 'Your order status has been updated.'}\n\n"
        "You can sign in to Uzfa Creations and track your order for the latest details."
    )
    port = int(os.getenv("SMTP_PORT", "587"))
    use_tls = os.getenv("SMTP_USE_TLS", "true").lower() in {"1", "true", "yes"}
    try:
        with smtplib.SMTP(host, port, timeout=15) as server:
            if use_tls:
                server.starttls()
            server.login(username, password)
            server.send_message(message)
    except (OSError, smtplib.SMTPException) as exc:
        raise RuntimeError("Order update email could not be sent") from exc