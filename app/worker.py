from datetime import datetime, timezone
from app.core.database import SessionLocal
from app import models
from app.core.mailer import send_email


def check_subscriptions():
    db = SessionLocal()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    try:
        subs = db.query(models.Subscription).filter(models.Subscription.is_notified == False).all()
        for sub in subs:
            days_left = (sub.expires_at - now).days
            if days_left <= sub.notify_days_before:
                subject = f"Подписка '{sub.name}' истекает через {days_left} дней"
                body = f"Подписка: {sub.name}\nДата окончания: {sub.expires_at.strftime('%Y-%m-%d')}\nОсталось: {days_left} дн.\nКонтакт: {sub.contact_info}"
                print(f"[ALERT] {subject}")
                send_email(sub.contact_info, subject, body)
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    check_subscriptions()