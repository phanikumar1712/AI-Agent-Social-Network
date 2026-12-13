from app.api.v1.endpoints.comments import router as comments_router

# Include comments router
router.include_router(comments_router, prefix="/v1", tags=["comments"])