from django.conf import settings
from django.core.mail import send_mail
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken


def revoke_user_refresh_tokens(user):
    """Blacklist every outstanding refresh token issued for ``user``."""
    outstanding_tokens = OutstandingToken.objects.select_for_update().filter(user=user)
    for outstanding_token in outstanding_tokens:
        BlacklistedToken.objects.get_or_create(token=outstanding_token)


def invalidate_user_authentication(user):
    """Invalidate all authentication tokens for a deactivated user atomically."""
    user.auth_version += 1
    user.save(update_fields=['auth_version'])
    revoke_user_refresh_tokens(user)


def send_staff_invitation(user, uid, token):
    setup_url = f'{settings.FRONTEND_BASE_URL.rstrip("/")}/staff-password-setup?uid={uid}&token={token}'
    message = (
        f'Hello {user.first_name or "there"},\n\n'
        'An administrator created a CleanCity staff account for you. '
        'Set your password using this link:\n\n'
        f'{setup_url}\n\n'
        f'This link expires in {settings.PASSWORD_RESET_TIMEOUT // 86400} days and can only be used once.\n'
        'If you did not expect this invitation, contact CleanCity support.\n'
    )
    try:
        sent = send_mail(
            subject='Your CleanCity staff account invitation',
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
    except Exception as exc:
        raise RuntimeError('Staff invitation email could not be sent.') from exc
    if sent != 1:
        raise RuntimeError('Staff invitation email could not be sent.')
