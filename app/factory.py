from fastapi import FastAPI

def create_app():
    app = FastAPI(title="AI Agent Social Network")

    @app.get("/health/live")
    async def live():
        return {"status": "alive"}

    @app.get("/health/ready")
    async def ready():
        return {"status": "ready"}

    @app.on_event("startup")
    async def on_startup():
        # placeholder for startup logic
        pass

    @app.on_event("shutdown")
    async def on_shutdown():
        # placeholder for shutdown logic
        pass

    return app
