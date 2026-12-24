import logging
import threading

from app.database import SessionLocal
from app.services.job_collector import collect_all_jobs

logger = logging.getLogger("shortlistai.job_worker")
COLLECTION_INTERVAL_SECONDS = 6 * 60 * 60
_stop_event = threading.Event()


def collect_once():
    db = SessionLocal()
    try:
        result = collect_all_jobs(db)
        logger.info("Job collection completed: %s", result)
        return result
    finally:
        db.close()


def run_worker():
    logger.info("Job worker started; collection interval is six hours")
    while not _stop_event.is_set():
        try:
            collect_once()
        except Exception:
            logger.exception("Job collection failed; the worker will retry after the interval")
        _stop_event.wait(COLLECTION_INTERVAL_SECONDS)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        run_worker()
    except KeyboardInterrupt:
        _stop_event.set()
