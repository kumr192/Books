"""Sweep job directories older than RETENTION_SECONDS.

Run via Railway Cron, e.g. every 15 min:
    python scripts/cleanup.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import settings  # noqa: E402
from app.storage import purge_job  # noqa: E402


def main() -> None:
    cutoff = time.time() - settings.retention_seconds
    purged = 0
    for d in settings.data_dir.iterdir():
        if not d.is_dir():
            continue
        try:
            mtime = d.stat().st_mtime
        except FileNotFoundError:
            continue
        if mtime < cutoff:
            purge_job(d.name)
            purged += 1
    print(f"cleanup: purged {purged} job dir(s) older than {settings.retention_seconds}s")


if __name__ == "__main__":
    main()
