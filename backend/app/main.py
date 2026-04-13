from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import router as api_router
from app.tasks.scheduler import setup_scheduler, scheduler
from app.utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    logger.info("IndexOps Workbench starting up...")
    setup_scheduler()
    yield
    scheduler.shutdown(wait=False)
    logger.info("IndexOps Workbench shutting down...")


app = FastAPI(
    title="IndexOps Workbench",
    description="End-to-end index operations support system",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)


@app.get("/")
async def root():
    return {
        "name": "IndexOps Workbench",
        "version": "0.1.0",
        "docs": "/docs",
    }
