from django.core.mail import send_mail
from django.conf import settings


def send_otp_code(user, otp_obj):
    subject = f"Abuzay Market — Tasdiqlash kodingiz: {otp_obj.code}"
    message = (
        f"Assalomu alaykum, {user.username}!\n\n"
        f"Abuzay Market hisobingizni tasdiqlash kodi (OTP): {otp_obj.code}\n\n"
        f"Kod 10 daqiqa amal qiladi."
    )
    try:
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False)
        return True
    except Exception:
        return False
