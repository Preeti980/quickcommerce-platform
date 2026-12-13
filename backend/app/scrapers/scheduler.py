import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import settings
from app.db.session import SessionLocal
from app.services import pipeline_service

log = logging.getLogger(__name__)
_scheduler: BackgroundScheduler | None = None


def refresh_tracked_queries() -> None:
    """Runs on a timer: re-scrape every tracked query and append fresh price snapshots."""
    with SessionLocal() as db:
        for query in settings.tracked_queries_list:
            try:
                stats = pipeline_service.refresh_for_query(db, query)
                log.info("refreshed %r: %s", query, stats)
            except Exception:
                db.rollback()
                log.exception("scheduled refresh failed for %r", query)


def start() -> None:
    global _scheduler
    if _scheduler:
        return
    _scheduler = BackgroundScheduler(timezone="UTC")
    _scheduler.add_job(
        refresh_tracked_queries, "interval", minutes=settings.SCRAPE_INTERVAL_MINUTES,
        id="refresh_prices", max_instances=1, coalesce=True,
    )
    _scheduler.start()


def stop() -> None:
    global _scheduler
    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None
