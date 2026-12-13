from fastapi import FastAPI
from .core.middleware import RequestIDMiddleware

app = FastAPI()

app.add_middleware(RequestIDMiddleware)

@app.get("/health/live")
async def live():
    return {"status": "alive"}

@app.get("/health/ready")
async def ready():
    return {"status": "ready"}
