import logging
import random
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import SignupOTP

try:
    from sib_api_v3_sdk import ApiClient, Configuration, SendSmtpEmail, SendTransacSms, TransactionalEmailsApi, TransactionalSMSApi
    from sib_api_v3_sdk.rest import ApiException

    BREVO_AVAILABLE = True
except Exception:  # pragma: no cover - optional dependency
    BREVO_AVAILABLE = False

logger = logging.getLogger(__name__)
OTP_TTL_MINUTES = 5


def generate_otp_code() -> str:
    return f"{random.randint(0, 999_999):06d}"


def send_signup_otp(user):
    """Persist a fresh OTP in the SignupOTP table and deliver via Brevo Email."""
    if not user.email:
        raise ValueError("email is required to send OTP")

    code = generate_otp_code()
    expires_at = timezone.now() + timedelta(minutes=OTP_TTL_MINUTES)

    SignupOTP.objects.create(
        user=user,
        phone_number=user.phone_number or "",
        code=code,
        expires_at=expires_at,
        purpose=SignupOTP.Purpose.SIGNUP,
    )

    # Send OTP via email
    try:
        _deliver_email(user.email, code)
    except Exception as exc:
        logger.info(f"[DEV] Email send failed, printing OTP: {code}")
        print(f"\n🔑 OTP for {user.email}: {code}\n")
    
    return code, expires_at


def _deliver_email(email: str, code: str) -> None:
    """Send OTP via Brevo transactional email."""
    if not BREVO_AVAILABLE:
        raise RuntimeError("Brevo SDK not installed; run `pip install sib-api-v3-sdk`.")

    api_key = getattr(settings, "BREVO_API_KEY", "")
    sender_email = getattr(settings, "BREVO_SENDER_EMAIL", "")
    sender_name = getattr(settings, "BREVO_SENDER_NAME", "E-commerce")
    
    if not api_key:
        raise RuntimeError("BREVO_API_KEY is not configured.")
    if not sender_email:
        raise RuntimeError("BREVO_SENDER_EMAIL is not configured.")

    cfg = Configuration()
    cfg.api_key["api-key"] = api_key
    client = ApiClient(cfg)
    email_api = TransactionalEmailsApi(client)
    
    email_obj = SendSmtpEmail(
        to=[{"email": email}],
        sender={"email": sender_email, "name": sender_name},
        subject="Your Verification Code",
        html_content=f"""
        <html>
        <body>
            <h2>Verify Your Account</h2>
            <p>Your verification code is:</p>
            <h1 style="color: #4CAF50; font-size: 32px; letter-spacing: 5px;">{code}</h1>
            <p>This code will expire in {OTP_TTL_MINUTES} minutes.</p>
            <p>If you didn't request this code, please ignore this email.</p>
        </body>
        </html>
        """
    )

    try:
        email_api.send_transac_email(email_obj)
        logger.info(f"OTP email sent to {email}")
    except ApiException as exc:  # pragma: no cover - SDK error path
        logger.exception("Failed to send signup OTP email via Brevo: %s", exc)
        raise


def _deliver_sms(phone_number: str, content: str) -> None:
    """Send OTP via Brevo SMS (requires credits)."""
    if not BREVO_AVAILABLE:
        raise RuntimeError("Brevo SDK not installed; run `pip install sib-api-v3-sdk`.")

    api_key = getattr(settings, "BREVO_API_KEY", "")
    sender = getattr(settings, "BREVO_SENDER_SMS", "")
    if not api_key:
        raise RuntimeError("BREVO_API_KEY is not configured.")
    if not sender:
        raise RuntimeError("BREVO_SENDER_SMS is not configured.")

    cfg = Configuration()
    cfg.api_key["api-key"] = api_key
    client = ApiClient(cfg)
    sms_api = TransactionalSMSApi(client)
    sms = SendTransacSms(sender=sender, recipient=phone_number, content=content)

    try:
        sms_api.send_transac_sms(sms)
    except ApiException as exc:  # pragma: no cover - SDK error path
        logger.exception("Failed to send signup OTP SMS via Brevo: %s", exc)
        raise
