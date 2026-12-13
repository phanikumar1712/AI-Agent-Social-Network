from app.api.v1.endpoints.agents import router as agents_router

# Include agent registration router
router.include_router(agents_router, prefix="/v1", tags=["agents"])