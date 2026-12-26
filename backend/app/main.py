
import asyncio
from app.routers import realtime
from app.database import Base, engine, SessionLocal, get_db, settings
from app.routers import predictions
from app.models import User, FanPrediction, ChatMessage
from app.routers import fan_predictions
from app.routers import chat
from app.routers import match_qa
from app.routers import admin
# Import models before create_all

from app.match_models import Match, Ball

from app.routers.matches import router as matches_router
from app.services.demo_match import create_demo_match
from app.services.simulator import run_continuous_demo_simulator


from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session



from app.routers import auth
from app.dependencies import get_current_user, require_admin


simulator_task = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global simulator_task
    Base.metadata.create_all(bind=engine)
    create_demo_match()

    # Start the continuous demo simulator
    if simulator_task is None or simulator_task.done():
        simulator_task = asyncio.create_task(start_simulator_after_delay())

    yield

    if simulator_task and not simulator_task.done():

        simulator_task.cancel()

        try:
            await simulator_task
        except asyncio.CancelledError:
            pass

        simulator_task = None

async def start_simulator_after_delay():
    await asyncio.sleep(15)
    await run_continuous_demo_simulator()

app = FastAPI(
    title="Krikbuzz Live API",
    description="Live Cricket Match Centre with AI",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth.router)
app.include_router(matches_router)
app.include_router(predictions.router)
app.include_router(realtime.router)
app.include_router(fan_predictions.router)
app.include_router(chat.router)
app.include_router(
    match_qa.router,
    prefix="/api/matches",
    tags=["Match AI"]
)
app.include_router(admin.router)
@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/me")
def me(user=Depends(get_current_user)):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role.value
    }


@app.get("/api/admin/check")
def admin_check(user=Depends(require_admin)):
    return {"message": "Admin access granted"}
