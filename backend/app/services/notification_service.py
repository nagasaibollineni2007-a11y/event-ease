from app.extensions import db
from app.models import Notification, User
from app.services.email_service import is_smtp_configured, send_email


def notify_user(
    user_id: int,
    title: str,
    message: str,
    notification_type: str = "INFO",
    link: str | None = None,
    send_email_copy: bool = False,
):
    notif = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        link=link,
    )
    db.session.add(notif)

    if send_email_copy and is_smtp_configured():
        user = User.query.get(user_id)
        if user and user.email:
            send_email(user.email, f"Event Ease: {title}", message)

    return notif
