from fastapi import APIRouter

from app.api.v1 import health, prices, indices, constituents, validation, incidents, publish

router = APIRouter(prefix="/api/v1")

router.include_router(health.router, tags=["Health"])
router.include_router(prices.router, prefix="/prices", tags=["Prices"])
router.include_router(indices.router, prefix="/indices", tags=["Indices"])
router.include_router(constituents.router,
                      prefix="/constituents", tags=["Constituents"])
router.include_router(
    validation.router, prefix="/validation", tags=["Validation"])
router.include_router(
    incidents.router, prefix="/incidents", tags=["Incidents"])
router.include_router(publish.router, prefix="/publish", tags=["Publish"])
