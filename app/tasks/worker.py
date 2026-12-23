from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_client = Celery(
    "library_worker",
    broker=settings.redis_url,
    backend=settings.redis_url,
)


@celery_client.task
def notify_book_added(email: str, book_title: str) -> str:
    message = f"[NOTIFY] {email}: book '{book_title}' added to library"
    print(message)
    return message