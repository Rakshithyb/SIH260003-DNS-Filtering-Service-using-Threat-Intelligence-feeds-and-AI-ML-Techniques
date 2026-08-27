from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings, get_cors_origins
from app.db import engine, Base, SessionLocal
from app.models.user import User
from app.models.settings import Settings
from app.models.incident import Incident
from app.security import get_password_hash
from contextlib import asynccontextmanager
from app.services.dns_server import start_dns_server, stop_dns_server
from sqlalchemy import text
import logging

logger = logging.getLogger(__name__)

def migrate_device_schema(db):
    try:
        # Check existing columns in the devices table
        result = db.execute(text("PRAGMA table_info(devices)")).fetchall()
        existing_columns = [row[1] for row in result]
        
        columns_to_add = {
            "display_name": "VARCHAR",
            "device_type": "VARCHAR DEFAULT 'unknown'",
            "operating_system": "VARCHAR DEFAULT 'unknown'",
            "identity_source": "VARCHAR DEFAULT 'unknown'",
            "identity_confidence": "FLOAT DEFAULT 0.0",
            "blocked_queries": "INTEGER DEFAULT 0"
        }
        
        for col_name, col_type in columns_to_add.items():
            if col_name not in existing_columns:
                logger.info(f"Migration: Adding column {col_name} to devices table")
                db.execute(text(f"ALTER TABLE devices ADD COLUMN {col_name} {col_type}"))
                db.commit()
    except Exception as e:
        logger.error(f"Migration error: {e}")

def migrate_phase5_schema(db):
    try:
        # 1. Incidents Table
        inc_result = db.execute(text("PRAGMA table_info(incidents)")).fetchall()
        inc_cols = [row[1] for row in inc_result]
        
        inc_columns_to_add = {
            "query_id": "VARCHAR",
            "device_id": "VARCHAR",
            "domain": "VARCHAR",
            "action": "VARCHAR",
            "threat_category": "VARCHAR",
            "threat_score": "FLOAT",
            "ml_score": "FLOAT",
            "threat_intel_match": "INTEGER",
            "threat_intel_sources": "JSON",
            "rule_match": "VARCHAR",
            "rule_reason": "VARCHAR",
            "final_reason": "VARCHAR",
            "dns_response": "VARCHAR"
        }
        for col_name, col_type in inc_columns_to_add.items():
            if col_name not in inc_cols:
                logger.info(f"Migration: Adding column {col_name} to incidents table")
                db.execute(text(f"ALTER TABLE incidents ADD COLUMN {col_name} {col_type}"))
                db.commit()

        # 2. Queries Table
        q_result = db.execute(text("PRAGMA table_info(queries)")).fetchall()
        q_cols = [row[1] for row in q_result]
        
        q_columns_to_add = {
            "action": "VARCHAR",
            "threat_category": "VARCHAR",
            "ml_score": "FLOAT",
            "threat_intel_match": "INTEGER",
            "threat_intel_sources": "JSON",
            "rule_match": "VARCHAR",
            "rule_reason": "VARCHAR",
            "final_reason": "VARCHAR",
            "dns_response": "VARCHAR"
        }
        for col_name, col_type in q_columns_to_add.items():
            if col_name not in q_cols:
                logger.info(f"Migration: Adding column {col_name} to queries table")
                db.execute(text(f"ALTER TABLE queries ADD COLUMN {col_name} {col_type}"))
                db.commit()
    except Exception as e:
        logger.error(f"Phase 5 Migration error: {e}")

def migrate_feed_schema(db):
    try:
        # 1. Feed Status Table
        result = db.execute(text("PRAGMA table_info(feed_status)")).fetchall()
        if not result:
            logger.info("Migration: Creating feed_status table")
            db.execute(text("""
                CREATE TABLE feed_status (
                    name VARCHAR PRIMARY KEY,
                    status VARCHAR,
                    last_sync DATETIME,
                    indicator_count INTEGER DEFAULT 0,
                    error_message VARCHAR
                )
            """))
            db.commit()
    except Exception as e:
        logger.error(f"Feed Schema Migration error: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup event
    Base.metadata.create_all(bind=engine)
    
    # Seed admin user if none exists
    db = SessionLocal()
    try:
        migrate_device_schema(db)
        migrate_phase5_schema(db)
        migrate_feed_schema(db)
        admin = db.query(User).filter(User.email == settings.ADMIN_EMAIL).first()
        if not admin:
            hashed_pw = get_password_hash(settings.ADMIN_PASSWORD)
            new_admin = User(email=settings.ADMIN_EMAIL, hashed_password=hashed_pw)
            db.add(new_admin)
            
        # Seed default settings if empty
        app_settings = db.query(Settings).first()
        if not app_settings:
            default_settings = Settings(id=1, ml_threshold=85.0, notify_email=True, notify_slack=False)
            db.add(default_settings)
            
        db.commit()
    finally:
        db.close()
    
    await start_dns_server()
    
    yield
    # Shutdown event
    await stop_dns_server()

from app.routers import auth, queries, lookup, analytics, lists, settings as settings_router, incidents, ws, devices, threats
from app.jobs.feed_sync import start_jobs

app = FastAPI(title="SentraDNS API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(queries.router)
app.include_router(lookup.router)
app.include_router(analytics.router)
app.include_router(lists.router)
app.include_router(settings_router.router)
app.include_router(incidents.router)
app.include_router(ws.router)
app.include_router(devices.router)
app.include_router(threats.router)

@app.on_event("startup")
def start_background_tasks():
    start_jobs()
