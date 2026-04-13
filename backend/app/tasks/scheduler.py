"""APScheduler job definitions.

Defines the daily pipeline: ingest → calculate → validate → publish.
"""

from datetime import date

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database.connection import AsyncSessionLocal
from app.models.rebalance import JobRun
from app.services.calculation_service import calculate_index_level
from app.services.validation_service import run_validation
from app.services.publish_service import evaluate_publish
from app.utils.logger import logger

scheduler = AsyncIOScheduler()


async def daily_pipeline():
    """Run the full daily index pipeline."""
    calc_date = date.today()
    logger.info(f"Starting daily pipeline for {calc_date}")

    async with AsyncSessionLocal() as db:
        job = JobRun(job_name="daily_pipeline", status="RUNNING")
        db.add(job)
        await db.flush()

        try:
            # Step 1: Calculate index
            calc_result = await calculate_index_level(db, calc_date)
            logger.info(f"Calculation: {calc_result.message}")

            # Step 2: Run validation
            val_result = await run_validation(db, calc_date)
            logger.info(f"Validation: {val_result.message}")

            # Step 3: Evaluate publish
            pub_result = await evaluate_publish(db, calc_date)
            logger.info(f"Publish decision: {pub_result.decision}")

            job.status = "SUCCESS"
            job.records_processed = val_result.total_rules

            await db.commit()
            logger.info(f"Daily pipeline completed for {calc_date}")

        except Exception as e:
            job.status = "FAILED"
            job.error_message = str(e)
            await db.commit()
            logger.error(f"Daily pipeline failed: {e}")


def setup_scheduler():
    """Configure and start the scheduler."""
    if not settings.SCHEDULER_ENABLED:
        logger.info("Scheduler disabled")
        return

    scheduler.add_job(
        daily_pipeline,
        "cron",
        hour=settings.DAILY_CALC_HOUR,
        minute=settings.DAILY_CALC_MINUTE,
        day_of_week="mon-fri",
        id="daily_pipeline",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(
        f"Scheduler started: daily pipeline at {settings.DAILY_CALC_HOUR}:{settings.DAILY_CALC_MINUTE:02d}"
    )
