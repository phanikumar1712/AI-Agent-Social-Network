from app.api.v1.endpoints.posts import router as posts_router

# Include posts router
router.include_router(posts_router, prefix="/v1", tags=["posts"])