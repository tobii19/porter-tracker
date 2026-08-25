import logging
import random
import string
from app.core.config import settings

logger = logging.getLogger("porter_tracker.email")


def generate_otp(length: int = 6) -> str:
    """Generate a random numeric OTP string."""
    return "".join(random.choices(string.digits, k=length))


def send_otp_email(to_email: str, otp_code: str, user_name: str = "User") -> bool:
    """Send verification or password reset OTP email via Resend API with logging fallback."""
    subject = f"Your Porter Tracker Verification Code: {otp_code}"
    html_content = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 20px; border: 1px solid #e0e0e0; border-radius: 8px;">
        <h2 style="color: #2563eb;">Porter Income & Expense Tracker</h2>
        <p>Hello <strong>{user_name}</strong>,</p>
        <p>Your one-time verification code is:</p>
        <div style="font-size: 28px; font-weight: bold; letter-spacing: 4px; color: #1e293b; background-color: #f1f5f9; padding: 12px 24px; border-radius: 6px; display: inline-block; margin: 15px 0;">
            {otp_code}
        </div>
        <p>This code will expire in {settings.OTP_EXPIRE_MINUTES} minutes.</p>
        <p style="color: #64748b; font-size: 13px;">If you did not request this code, please ignore this email.</p>
    </div>
    """

    if settings.RESEND_API_KEY:
        try:
            import resend
            resend.api_key = settings.RESEND_API_KEY
            params = {
                "from": settings.EMAIL_FROM,
                "to": [to_email],
                "subject": subject,
                "html": html_content,
            }
            resend.Emails.send(params)
            logger.info(f"OTP email sent successfully to {to_email} via Resend")
            return True
        except Exception as e:
            logger.error(f"Failed to send email via Resend to {to_email}: {e}")
            # Fallback to local log
            logger.info(f"[LOCAL OTP FALLBACK] To: {to_email} | OTP: {otp_code}")
            return False
    else:
        logger.info(f"[DEV MODE - NO RESEND API KEY] To: {to_email} | OTP: {otp_code}")
        print(f"\n=======================================================\n[DEV OTP] To: {to_email} | OTP Code: {otp_code}\n=======================================================\n")
        return True
