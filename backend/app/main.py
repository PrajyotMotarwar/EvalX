import os
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, Response
from redis import Redis
from app.auth import router as auth_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    missing = [key for key in ("DATABASE_URL", "REDIS_URL") if not os.getenv(key)]
    if missing:
        raise RuntimeError("Missing required configuration: " + ", ".join(missing))
    yield


app = FastAPI(title="EvalX API", version="0.1.0", lifespan=lifespan)
app.include_router(auth_router)


@app.get("/api/v1/health")
def health(response: Response):
    checks = {}
    try:
        with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3) as conn:
            conn.execute("SELECT 1")
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "unavailable"
    try:
        Redis.from_url(os.environ["REDIS_URL"], socket_connect_timeout=3).ping()
        checks["redis"] = "ok"
    except Exception:
        checks["redis"] = "unavailable"
    healthy = all(value == "ok" for value in checks.values())
    if not healthy:
        response.status_code = 503
    return {"status": "ok" if healthy else "unavailable", "checks": checks}
