from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.config import settings
from app.database import Base, engine, SessionLocal
from app.routers import radar
from app.schemas import SyncRequest

Base.metadata.create_all(bind=engine)

app = FastAPI(title="YouTube Gaming Trends & Shorts Radar API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(radar.router)

scheduler = AsyncIOScheduler()


async def scheduled_daily_job():
    db = SessionLocal()
    try:
        await radar.sync_daily_gaming_trends(SyncRequest(region_code=settings.default_region), db=db)
    except Exception as e:
        print(f"[Scheduler Error] {e}")
    finally:
        db.close()


@app.on_event("startup")
async def startup_event():
    scheduler.add_job(scheduled_daily_job, "cron", hour=9, minute=0)
    scheduler.start()


@app.get("/health")
def health_check():
    return {"status": "ok"}
