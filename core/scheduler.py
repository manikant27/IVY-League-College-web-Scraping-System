import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from django.conf import settings

logger = logging.getLogger(__name__)

_scheduler = None


def scheduled_scrape_job():
    logger.info("=== Scheduled scrape started ===")
    try:
        from core.scraper import scrape_all_universities
        results = scrape_all_universities()
        for r in results:
            logger.info(f"  [{r['status']}] {r['university']}: {r['message']}")
    except Exception as e:
        logger.error(f"Scheduler error: {e}")
    logger.info("=== Scheduled scrape finished ===")


def start_scheduler():
    global _scheduler

    if _scheduler and _scheduler.running:
        logger.info("Scheduler already running.")
        return

    interval_minutes = getattr(settings, 'SCRAPE_INTERVAL_MINUTES', 30)

    _scheduler = BackgroundScheduler()

    _scheduler.add_job(
        func=scheduled_scrape_job,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id='scrape_all',
        name='Scrape all Ivy League universities',
        replace_existing=True,
        max_instances=1,
    )

    _scheduler.start()
    logger.info(
        f"APScheduler started. "
        f"Scraping every {interval_minutes} minutes."
    )


def stop_scheduler():
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("APScheduler stopped.")


def get_scheduler_status() -> dict:
    global _scheduler

    if not _scheduler or not _scheduler.running:
        return {'running': False, 'jobs': [], 'next_run': None}

    jobs = []
    for job in _scheduler.get_jobs():
        jobs.append({
            'id': job.id,
            'name': job.name,
            'next_run': str(job.next_run_time) if job.next_run_time else 'N/A',
        })

    return {
        'running': True,
        'jobs': jobs,
        'next_run': jobs[0]['next_run'] if jobs else None,
    }
