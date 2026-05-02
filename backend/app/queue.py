from redis import Redis
from rq import Queue

from app.config import settings

_redis: Redis | None = None


def get_redis() -> Redis:
    global _redis
    if _redis is None:
        _redis = Redis.from_url(settings.redis_url)
    return _redis


def get_queue() -> Queue:
    return Queue(settings.queue_name, connection=get_redis(), default_timeout=60 * 60 * 3)


def status_key(job_id: str) -> str:
    return f"clearcast:status:{job_id}"


def update_status(job_id: str, *, state: str, stage: str, progress: int, message: str = "") -> None:
    r = get_redis()
    r.hset(
        status_key(job_id),
        mapping={"state": state, "stage": stage, "progress": progress, "message": message},
    )
    r.expire(status_key(job_id), settings.retention_seconds)


def read_status(job_id: str) -> dict | None:
    r = get_redis()
    raw = r.hgetall(status_key(job_id))
    if not raw:
        return None
    decoded = {k.decode(): v.decode() for k, v in raw.items()}
    decoded["progress"] = int(decoded.get("progress", 0))
    return decoded
