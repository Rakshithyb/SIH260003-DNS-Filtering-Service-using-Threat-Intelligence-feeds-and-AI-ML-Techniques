import time
from apscheduler.schedulers.background import BackgroundScheduler
from app.db import SessionLocal
from app.services.threat_intel import sync_all_feeds
from app.jobs.traffic_simulator import simulate_query

scheduler = BackgroundScheduler()

def scheduled_sync_job():
    db = SessionLocal()
    try:
        sync_all_feeds(db)
    finally:
        db.close()

def scheduled_traffic_job():
    # To simulate continuous traffic, we trigger simulate_query 
    # a few times every interval
    for _ in range(5):
        simulate_query()
        time.sleep(0.5)

def start_jobs():
    if not scheduler.running:
        # Run threat intel sync every 15 minutes
        scheduler.add_job(scheduled_sync_job, 'interval', minutes=15, id='feed_sync', replace_existing=True)
        # Run traffic simulator every 5 seconds (generating 5 queries per 5s)
        scheduler.add_job(scheduled_traffic_job, 'interval', seconds=5, id='traffic_sim', replace_existing=True)
        
        scheduler.start()
        
        # Trigger an initial sync immediately on startup in a separate thread so it doesn't block startup
        import threading
        threading.Thread(target=scheduled_sync_job).start()
